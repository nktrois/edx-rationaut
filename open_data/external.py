"""Reproduce the external checks. Opt-in download, HTTPS, pinned SHA-256, no code execution."""
import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import urllib.request
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edx import ROOT, np, Image, lire, config
from calculs import bloc, prepare, rapport, stats, filtre
from audit import attestations
from langue import tr

DATA=ROOT/"public_data"
FILES={
    "Fast.7z":(17167544,"Fast%20Map.7z",1261988,"69595b3a426f46ecd8429b9f0f5ef845bfbf5faee72b5aa4290e4e60b68d80c5"),
    "Slow.7z":(17167545,"Slow%20Map.7z",9436993,"3e247564dbb29478c54af2cd6e0a62d23c91955c01d5504de770bde01f841d64"),
    "maps.csv":(17748462,"20min_element_map_valid.csv",14611005,"f270c20ab80e1ba92cb125829be11e8ce99a78eb7df1512b0c0d0fd6eb6ff15c"),
    "alloy.spd":(13834660,"Fig10_EDS_AlTiNbMoCr_as-sintered.spd",56321068,"1b106fa2a4e1ad0b3cb9df4c16e2303b586359c2368b05ce36233f07a1adc8b7")}


def check(condition,msg):
    if not condition:
        raise ValueError(msg)


def acquire(download):
    DATA.mkdir(exist_ok=True)
    for name,(record,member,n,h) in FILES.items():
        p=DATA/name
        if not p.exists() and download:
            with urllib.request.urlopen(f"https://zenodo.org/api/records/{record}/files/{member}/content",timeout=120) as stream:
                raw=stream.read(n+1)
            check(len(raw)==n and hashlib.sha256(raw).hexdigest()==h,name)
            with p.open("xb") as dst:
                dst.write(raw)
        check(p.is_file() and p.stat().st_size==n and hashlib.sha256(p.read_bytes()).hexdigest()==h,
              f"{name} missing or modified, see --download")


# Spectrum channels of the alloy map, 10 eV each: Nb La 2.17 keV, Mo La 2.29 keV, Ti Ka 4.51 keV.
LINES={"Nb":217,"Mo":229,"Ti":451}


def alloy():
    """Integer counts in 11-channel windows of the AlTiNbMoCr map (EDAX .spd, one byte per channel)."""
    raw=(DATA/"alloy.spd").read_bytes()
    check(raw[:15]==b"MAPSPECTRA_DATA","spd header")
    _,n,w,h,channels,width=np.frombuffer(raw[16:40],"<i4")
    check((n,w,h,channels,width)==(51200,256,200,1100,1),"spd layout")
    cube=np.frombuffer(raw,"u1",offset=1068).reshape(h,w,channels)
    spectrum=cube.sum((0,1),dtype="int64")
    for k,c in LINES.items():
        check(abs(int(spectrum[c-4:c+5].argmax())-4)<=1,f"{k} peak position")
    return {k:cube[:,:,c-5:c+6].sum(2,dtype="int64") for k,c in LINES.items()}


def normalized():
    a=np.loadtxt(DATA/"maps.csv",delimiter=",",skiprows=1)
    check(a.shape==(495*266,16),"grid")
    y,x=np.indices((266,495))
    check(np.array_equal(a[:,:2],np.c_[x.ravel(),y.ravel()]),"ordering")
    sums=a[:,2:].sum(1)
    check(np.max(np.abs(sums-100))<.0001,"normalized?")
    fe=a[:,5].reshape(y.shape)
    out={"n":len(a),"sum_range":[float(sums.min()),float(sums.max())]}
    for k,j in [("O",10),("Si",13)]:
        m=a[:,j].reshape(y.shape)
        path=DATA/(k+"_normalized.csv")
        np.savetxt(path,m,fmt="%.12g",delimiter=",")
        try:
            lire(path,"B")
        except ValueError as exc:
            check(str(exc)==tr("Comptages entiers requis"),str(exc))
        else:
            raise AssertionError("normalized grid accepted as counts")
        z=rapport(prepare(m,"A",1,0),prepare(fe,"A",1,0),10,.35)
        np.testing.assert_allclose(z["ratio"],m/fe,rtol=1e-12)
        out[k+"_Fe"]=dict(median=float(np.median(z["ratio"])),B_rejected=True)
    return out

# Fixed channel bands selected from integrated peak locations. No energy assignment.
CENTRES=[23,74,124,191,317]


def held_out(x,y):
    # Repeated photon partitions on one recorded field, not independent acquisitions.
    # Predict held-out band share, using the training partition only to select blocks.
    rng=np.random.default_rng(20261218)
    rows=[]
    for b in (8,16,32):
        sx,sy=bloc(x,b),bloc(y,b)
        scores=[]
        for _ in range(32):
            a=rng.binomial(sx.astype("int64"),.5)
            c=rng.binomial(sy.astype("int64"),.5)
            ok=rapport((a,a),(c,c),10,.35)["valide"]
            if not ok.any():
                continue
            tx,ty=(sx-a)[ok],(sy-c)[ok]
            al,cl=a[ok],c[ok]
            n=(tx+ty).sum()
            if n==0:
                continue
            # Mean log loss per reserved photon, without fitting to the reserved set.
            def loss(p):
                return float(-(tx*np.log(p)+ty*np.log1p(-p)).sum()/n)
            local=al/(al+cl)
            pooled=al.sum()/(al+cl).sum()
            scores.append([ok.mean(),loss(pooled)-loss(local),loss(rng.permutation(local))-loss(local)])
        row={"block":b,"partitions_with_valid_blocks":len(scores)}
        if scores:
            z=np.array(scores)
            row.update(mean_coverage=float(z[:,0].mean()),gain_vs_constant=float(z[:,1].mean()),
                       gain_vs_shuffle=float(z[:,2].mean()),positive_vs_constant=int((z[:,1]>0).sum()))
        rows.append(row)
    return rows

def cube(typ,tar):
    file=DATA/(typ+".7z")
    folder=typ+" Map/"
    number="2" if typ=="Fast" else "1"
    images={}
    for key,line,channel in [("Al","Al K_alpha_1","B"),("C","C K_alpha_1,2","R"),("Ni","Ni L_alpha_1,2","G")]:
        member=folder+line+" Map Data "+number+".png"
        p=DATA/(typ+key+".png")
        p.write_bytes(subprocess.check_output([tar,"-xOf",str(file),member]))
        images[key]=lire(p,"A",channel)
    h,w=images["Ni"].shape
    check((h,w)==((508,1722) if typ=="Fast" else (505,1724)),"dimensions")
    member=folder+("Raw EDS Fast Map.raw" if typ=="Fast" else "Raw EDS Slow map.raw")
    dt=np.dtype("u1" if typ=="Fast" else "<u2")
    bands={k:np.zeros((h,w),float) for k in CENTRES}
    spectrum=[]
    with subprocess.Popen([tar,"-xOf",str(file),member],stdout=subprocess.PIPE) as p:
        for i in range(1024):
            plane=np.frombuffer(p.stdout.read(h*w*dt.itemsize),dt).reshape(h,w)
            spectrum.append(int(plane.sum()))
            for k in CENTRES:
                if abs(i-k)<=5:
                    bands[k]+=plane
        check(not p.stdout.read(1) and p.wait()==0,"cube length")
    check(sum(spectrum)==(293141 if typ=="Fast" else 4757017),"total")
    np.savetxt(DATA/(typ+"_spectrum.csv"),spectrum,fmt="%d")
    # Integer band sums, reused by gallery.py.
    np.savez_compressed(DATA/(typ+"_bands.npz"),**{f"b{k}":m.astype("uint16") for k,m in bands.items()})
    # Coarse spatial correspondence is a diagnostic only, never used to assign a line.
    def coarse(a):
        return bloc(a,16).ravel()
    corr={str(k):{e:float(np.corrcoef(coarse(m),coarse(images[e]))[0,1]) for e in images}
          for k,m in bands.items()}
    a=rapport(prepare(images["Al"],"A",1,0),prepare(images["Ni"],"A",1,0),10,.35)
    check("u" not in a,"uncertainty on rendered image")
    rendered=stats(a,None,None)
    # Exercise B on the integer planes with unverified calibration. No directional calls.
    c=config(dict(niveau="B",cartes={"w124":{"fichier":"w124.csv"},"w191":{"fichier":"w191.csv"}},
                  rapports=[dict(x="w124",y="w191")]))
    check(len(attestations(c))==5,"unexpected inference")
    rows=[]
    for b in (1,4,8,16,32):
        x=prepare(bands[124],"B",b,0)
        y=prepare(bands[191],"B",b,0)
        r=rapport(x,y,10,.35)
        # Separate direct calculation for the unfiltered counts.
        sx,sy=x[0],y[0]
        direct=(sx>=10)&(sy>=10)&(sx+sy<=.35**2*sx*sy)
        check(np.array_equal(direct,r["valide"]),"mask mismatch")
        rows.append(dict(block=b,valid=int(direct.sum()),total=direct.size,coverage=float(direct.mean())))
    return dict(shape=[h,w],sum_all=sum(spectrum),per_pixel=sum(spectrum)/(w*h),
                A_Al_Ni=rendered,correlations=corr,exploratory_124_191=rows,held_out_124_191=held_out(bands[124],bands[191]),held_out_317_191=held_out(bands[317],bands[191]))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--download",action="store_true",help="Fetch only the pinned public Zenodo files")
    args=cli.parse_args()
    acquire(args.download)
    # Git for Windows ships GNU tar, which cannot read 7z. Prefer the system bsdtar.
    system=os.path.join(os.environ.get("SystemRoot",""),"System32","tar.exe")
    tar=shutil.which("bsdtar") or (system if os.path.isfile(system) else shutil.which("tar"))
    check(tar,"bsdtar with 7z support required")
    result={"normalized":normalized()}
    for typ in ("Fast","Slow"):
        result[typ]=cube(typ,tar)
    result["sha256"]={k:v[-1] for k,v in FILES.items()}
    text=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
    (DATA/"external_metrics.json").write_text(text,encoding="utf-8")
    print(text)

