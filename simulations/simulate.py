"""Banc SYNTHÉTIQUE. Les fractions idéales ne sont pas un modèle spectral d'EDX."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edx import ROOT, SYN, run, export, np, plt, Image, csv, json
from calculs import bloc, filtre, prepare, rapport
from langue import choisir, tr
from scipy.ndimage import distance_transform_edt
from scipy.stats import binomtest

D=ROOT/(SYN+"_banc")
D.mkdir(exist_ok=True)
P=SYN+"_"
SEED=181226
N=40
LEVELS=(5,10,20,50,100,200,500)
MODES={"brut":(1,0),"sigma1":(1,1),"sigma2":(1,2),"bloc2":(2,0),"bloc4":(4,0)}
Y,X=np.indices((96,128))
DISKS=[(25,21,4),(67,42,9),(43,96,16)]
DIST=np.array([np.hypot(X-x,Y-y) for y,x,r in DISKS])
OBJ=np.array([d<=r for d,(_,_,r) in zip(DIST,DISKS)])
IN=OBJ.any(0)
FAR=distance_transform_edt(~IN)>9
G=(.65+.70*X/127)*np.where(Y>43+15*np.sin(X/17),.54,1.)
T=.45+.55*(G-G.min())/np.ptp(G)
C={k:np.where(IN,i,m) for k,m,i in [("Fe",.78,.50),("Cr",.18,.10),("Si",.015,.15),("O",.025,.25)]}
TH={"Si":.10,"O":.18}


def path(name):
    return D/(P+name)


def table(name,rows):
    with path(name+".csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def expand(a,b):
    return a.repeat(b,0).repeat(b,1)


def analyse(a,y,b,s):
    return rapport(prepare(a,"B",b,s),prepare(y,"B",b,s),10,.35)


def examples():
    rng=np.random.default_rng(SEED+1)
    np.savez_compressed(path("verite.npz"),**C,disques=OBJ,relief=G,transmission=T,matrice=FAR)
    def rel(name):
        return path(name).relative_to(ROOT).as_posix()
    Image.fromarray(FAR.astype("uint8")*255).save(path("matrice.png"))
    for level in ("A","B"):
        cfg=dict(verification={'coups_bruts': True, 'fenetres_independantes': True, 'expositions_comparables': True, 'alignement_verifie': True, 'seuil_predefini': True} if level=="B" else {},synthetique=True,niveau=level,bloc=1,sigma=1,pixel_um=.2,
                 matrice=rel("matrice.png"),cartes={},rapports=[])
        for i,k in enumerate(C):
            a=G*C[k]/.78
            if level=="B":
                name=k+(".csv" if k=="Fe" else ".tif")
                counts=rng.poisson(100*a)
                if k=="Fe":
                    np.savetxt(path(name),counts,delimiter=",",fmt="%d")
                else:
                    Image.fromarray(counts.astype("uint16")).save(path(name))
                cfg["cartes"][k]=dict(fichier=rel(name))
            else:
                name=k+".png"
                rgb=np.zeros((*G.shape,3),dtype="uint8")
                rgb[:,:,i%3]=np.rint(a*180).astype("uint8")
                Image.fromarray(rgb).save(path(name))
                cfg["cartes"][k]=dict(fichier=rel(name),canal="RGB"[i%3])
            if k!="Fe":
                cfg["rapports"].append(dict(x=k,y="Fe",seuil=TH.get(k),max_carte={"Cr":.35,"Si":.45,"O":.75}[k]))
        dest=path("config_"+level+".json")
        dest.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding="utf8")
        run(dest)


def relief():
    rows=[]
    for title,a,truth in [("O_seul",G,1),("O_Fe_commun",G/G,1),("O_Fe_differentiel",G*T/G,1),
                          ("O_Fe_decale_2px",G/np.roll(G,2,axis=1),1)]:
        z=a[FAR & (X>=2)]
        rows.append(dict(mode=title,cv_pct=100*z.std()/z.mean(),biais_pct=100*(z.mean()-truth),
                         rmse_pct=100*np.sqrt(np.mean((z-truth)**2))))
    table("relief",rows)
    fig,axes=plt.subplots(1,3,figsize=(190/25.4,2.65),layout="constrained")
    fig.suptitle(tr(SYN)+tr("  ·  B  ·  espérances normalisées en matrice, sans bruit"))
    for ax,a,label in zip(axes,[G,G/G,T],["O seul","O/Fe, facteur commun","O/Fe, absorption distincte"]):
        im=ax.imshow(np.where(~IN,a,np.nan),vmin=.3,vmax=1.35,cmap="cividis",interpolation="nearest")
        ax.set_title(tr(label),fontsize=9)
        ax.set_axis_off()
    fig.colorbar(im,ax=axes,shrink=.64,label=tr("Signal / référence plane"))
    export(fig,path("relief"))


def size():
    rows=[]
    for mode,(b,s) in MODES.items():
        a=analyse(1e6*G*C["Si"],1e6*G*C["Fe"],b,s)
        z=expand(a["ratio"],b)>TH["Si"]
        for j,obj in enumerate(OBJ):
            area=np.sum(z & (DIST.argmin(0)==j))
            d0=2*np.sqrt(obj.sum()/np.pi)
            d=2*np.sqrt(area/np.pi)
            rows.append(dict(mode=mode,rayon_px=DISKS[j][2],diametre_vrai_px=d0,diametre_px=d,erreur_pct=100*(d/d0-1)))
    table("tailles",rows)


def bench():
    rng=np.random.default_rng(SEED)
    summary=[]
    detail=[]
    for count in LEVELS:
        batches={(k,m):[] for k in TH for m in MODES}
        for rep in range(N):
            data={k:rng.poisson(count*G*C[k]/.78) for k in ("Fe","Si","O")}
            for (k,mode),batch in batches.items():
                b,s=MODES[mode]
                out=analyse(data[k],data["Fe"],b,s)
                good=expand(out["valide"],b)
                above=expand(out["ratio"],b)>TH[k]
                hit=good & above
                found=[int(hit[o].mean()>=.5) for o in OBJ]
                row=dict(element=k,mode=mode,Fe=count,rep=rep,
                         fp_avant=above[FAR].mean(),fp_apres=hit[FAR].mean(),
                         couverture=good[FAR].mean(),rappel=hit[IN].mean(),
                         petit=found[0],moyen=found[1],grand=found[2])
                batch.append(row)
                detail.append(row)
        for (k,mode),batch in batches.items():
            r=dict(element=k,mode=mode,Fe=count)
            for key in list(batch[0])[4:]:
                v=np.array([a[key] for a in batch])
                r[key]=v.mean()
                r[key+"_sd"]=v.std(ddof=1)
            r["fp_par_valide"]=r["fp_apres"]/r["couverture"] if r["couverture"] else None
            r["ic95_inf_petit"]=binomtest(sum(a["petit"] for a in batch),N).proportion_ci().low
            summary.append(r)
    table("repetitions",detail)
    table("synthese",summary)
    fig,axes=plt.subplots(1,2,figsize=(190/25.4,3.2),layout="constrained")
    fig.suptitle(tr(SYN)+tr("  ·  B  ·  Si/Fe  ·  40 champs par niveau"))
    for ax,key,title in zip(axes,["petit","couverture"],["Disque de rayon 4 px détecté","Matrice exploitable"]):
        for m,color,style in zip(MODES,["black","#555555","#b5371f","#888888","black"],["-","--","-","-.",":"]):
            v=[100*r[key] for r in summary if r["mode"]==m and r["element"]=="Si"]
            ax.plot(LEVELS,v,color=color,ls=style,marker="o",ms=3,label=tr(m))
        ax.set(xscale="log",ylim=(-3,104),ylabel=tr(title)+" (%)",xlabel=tr("Fe nominal (coups / pixel)"))
        ax.set_xticks(LEVELS,labels=list(map(str,LEVELS)))
        ax.grid(axis="y",color=".9")
    axes[1].legend(frameon=False,loc="upper left",fontsize=7)
    export(fig,path("detection"))


def calibration():
    rng=np.random.default_rng(SEED+2)
    rows=[]
    for n in (5,50,500):
        # 5000 fenêtres indépendantes superposées sur un axe de répétition non filtré
        a=rng.poisson(.2*n,(5000,9,9))
        y=rng.poisson(n,a.shape)
        for label,idx in [("centre",(slice(None),4,4)),("coin",(slice(None),0,0))]:
            # Mêmes noyaux que le calcul principal, plans indépendants
            def stack(t):
                z=np.array([filtre(m,m,1) for m in t])
                return tuple(z[:,i][:,idx[1],idx[2]] for i in (0,1))
            out=rapport(stack(a),stack(y),10,.35)
            r=out["ratio"]
            u=out["u"]
            rows.append(dict(Fe=n,position=label,sd_empirique=np.nanstd(r,ddof=1),moyenne_u=np.nanmean(u),
                             biais=np.nanmean(r)-.2,couverture_196=np.nanmean(np.abs(r-.2)<=1.96*u),
                             fraction_valide=out["valide"].mean()))
    table("incertitude",rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Build the simulated maps and figures")
    parser.add_argument("--lang",choices=["en","fr"],default="en")
    choisir(parser.parse_args().lang)
    relief()
    size()
    bench()
    calibration()
    examples()

