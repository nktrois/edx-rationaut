"""Traitement local. py -3.11 -B edx.py config.json"""
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
for key in ("TMP","TEMP","TMPDIR","XDG_CACHE_HOME"):
    os.environ[key] = str(ROOT)
os.environ["MPLCONFIGDIR"] = str(ROOT/".mpl")
os.environ["MPLBACKEND"] = "Agg"
import argparse
import csv
import hashlib
import json
import re
import platform
from datetime import datetime
import numpy as np
import scipy
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
import PIL
from PIL import Image
from calculs import bloc, intersection, phase, prepare, rapport, stats
from langue import choisir, colonnes, tr

SYN = "SYNTHETIQUE"
DEFAULT = dict(synthetique=False,bloc=1,sigma=0,min_effectif=10,max_relatif=0.35,
               pixel_um=None,matrice=None,separateur=",",hist_classes=50)
RULE = "1 Y≤0 | 2 X≤0 (B) | 4 X insuffisant | 8 Y insuffisant | 16 u/R excessif"
FONT = "Arial"
try:
    font_manager.findfont(FONT,fallback_to_default=False)
except ValueError:
    FONT="DejaVu Sans"
mpl.rcParams.update({"font.family":FONT,"font.size":8,"pdf.fonttype":42,
                     "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":0.65,
                     "xtick.labelsize":7,"ytick.labelsize":7,"figure.facecolor":"white"})


def chemin(s):
    p = (ROOT/s).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError(tr("Chemin hors dossier interdit"))
    return p


def lire(path,niveau,canal=None,sep=","):
    ext=path.suffix.lower()
    if ext==".csv" and niveau!="A":
        a=np.loadtxt(path,delimiter=sep,ndmin=2,encoding="utf-8-sig",comments=None)
    elif ext in (".tif",".tiff",".png",".bmp"):
        with Image.open(path) as im:
            if getattr(im,"n_frames",1)!=1 or im.getexif().get(274,1)!=1:
                raise ValueError(tr("Exporter une seule carte non tournée"))
            if niveau=="B" and (im.format!="TIFF" or not im.mode.startswith("I;16")):
                raise ValueError(tr("B exige un TIFF gris 16 bits non signé ou un CSV de coups"))
            if im.mode in ("P","RGBA","LA") or "transparency" in im.info:
                tmp=im.convert("RGBA")
                if tmp.getchannel("A").getextrema()!=(255,255):
                    raise ValueError(tr("Canal transparent ambigu"))
                im=tmp.convert("RGB")
            if im.mode=="RGB" and niveau=="A":
                if canal not in ("R","G","B","luminance"):
                    raise ValueError(tr("Choisir R, G, B ou luminance pour chaque carte couleur"))
                rgb=np.asarray(im,dtype=float)
                a=rgb @ [0.2126,0.7152,0.0722] if canal=="luminance" else rgb[:,:,"RGB".index(canal)]
            elif im.mode in ("1","L","I","F") or im.mode.startswith("I;16"):
                if canal not in (None,"gris"):
                    raise ValueError(tr("Canal incompatible avec une carte grise"))
                a=np.asarray(im,dtype=float)
            else:
                raise ValueError(tr("Mode image non pris en charge"))
    else:
        raise ValueError(tr("Format non pris en charge pour ce niveau"))
    if a.ndim!=2 or a.size==0 or not np.isfinite(a).all() or a.min()<0:
        raise ValueError(tr("Plan 2D fini positif ou nul requis"))
    if niveau=="B" and np.any(a!=np.floor(a)):
        raise ValueError(tr("Comptages entiers requis"))
    if niveau=="ROI":
        if not (set(np.unique(a)) <= {0,1} or set(np.unique(a)) <= {0,255}):
            raise ValueError(tr("Masque de matrice binaire requis"))
        return a>0
    return a


def numero(x,zero=True):
    if type(x) not in (int,float) or not np.isfinite(x) or x<0 or (not zero and x==0):
        raise ValueError(tr("Valeur numérique hors domaine"))
    return x


def verifier(obj,allowed):
    if not isinstance(obj,dict) or set(obj)-set(allowed):
        raise ValueError(tr("Champs autorisés : {}").format(sorted(allowed)))


CONTROLES=['coups_bruts', 'fenetres_independantes', 'expositions_comparables', 'alignement_verifie', 'seuil_predefini']


def config(d):
    verifier(d, list(DEFAULT)+["niveau","cartes","rapports","verification"])
    c = {**DEFAULT,**d}
    v = c.setdefault("verification",{})
    verifier(v,CONTROLES)
    for k in CONTROLES:
        if type(v.setdefault(k,False)) is not bool:
            raise ValueError(tr("Attestation booléenne exigée pour {}").format(k))
    if c["niveau"] not in ("A","B") or type(c["synthetique"]) is not bool:
        raise ValueError(tr("Niveau A ou B et booléen requis"))
    for k in ("bloc","hist_classes"):
        if type(c[k]) is not int or c[k]<1:
            raise ValueError(tr("{} : entier positif requis").format(k))
    for k in ("min_effectif","max_relatif"):
        numero(c[k],False)
    numero(c["sigma"])
    if not isinstance(c["cartes"],dict) or not isinstance(c["rapports"],list):
        raise ValueError(tr("cartes doit être un objet, rapports une liste"))
    if c["pixel_um"] is not None:
        numero(c["pixel_um"],False)
    if c["separateur"] not in (",",";","\t"):
        raise ValueError(tr("Séparateur CSV incorrect"))
    seen=set()
    for nom,m in c["cartes"].items():
        if not re.fullmatch("[A-Za-z0-9-]+",nom) or nom.lower() in seen:
            raise ValueError(tr("Identifiants simples et distincts requis"))
        seen.add(nom.lower())
        verifier(m,["fichier","canal","dy_dx","fond","facteur"])
        m.setdefault("dy_dx",[0,0])
        m.setdefault("canal",None)
        m.setdefault("fond",None)
        m.setdefault("facteur",None)
        if c["niveau"]=="B" and m["canal"] is not None:
            raise ValueError(tr("Aucun canal en B"))
        if m["fond"] is not None:
            if not isinstance(m["fond"],str) or not m["fond"].strip():
                raise ValueError(tr("Nom du fond vide"))
            if c["niveau"]!="B":
                raise ValueError(tr("Fond réservé à B"))
            numero(m["facteur"],False)
        elif m["facteur"] is not None:
            raise ValueError(tr("Facteur sans fond"))
    seen=set()
    for p in c["rapports"]:
        verifier(p,["x","y","seuil","max_carte"])
        pair=(p["x"],p["y"])
        if pair in seen or len(set(pair))!=2 or not set(pair)<=set(c["cartes"]):
            raise ValueError(tr("Couple invalide ou dupliqué"))
        seen.add(pair)
        for k in ("seuil","max_carte"):
            if p.setdefault(k,None) is not None:
                numero(p[k],k=="seuil")
    if not seen:
        raise ValueError(tr("Aucun rapport demandé"))
    return c


def empreinte(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def export(fig,base):
    for ext in (".png",".pdf"):
        fig.savefig(str(base)+ext,dpi=450)
    plt.close(fig)


def echelle(ax,w,h,pixel):
    target=w*pixel*0.26
    exp=10**np.floor(np.log10(target))
    dist=max(d*exp for d in (1,2,5) if d*exp<=target)
    left=0.06
    end=left+dist/(pixel*w)
    for color,lw in [("black",4),("white",2)]:
        ax.plot([left,end],[0.085]*2,lw=lw,c=color,transform=ax.transAxes,solid_capstyle="butt")
    ax.text(left,0.125,f"{dist:g} µm",color="white",transform=ax.transAxes,fontsize=7,
            bbox=dict(boxstyle="square,pad=0.12",fc="black",ec="none"))


def figures(base,out,c,p):
    ok=out["valide"]
    r=out["ratio_masque"]
    values=r[ok]
    label=p["x"]+"/"+p["y"]
    b=c["niveau"]=="B"
    title=(tr(SYN)+"  ·  " if c["synthetique"] else "")+("B  ·  "+tr("coups") if b else "A  ·  "+tr("qualitatif"))
    label_u="u("+label+")"
    vmax=p["max_carte"] or (float(values.max()) if values.size and values.max()>0 else 1.)
    for mm,col in [(90,1),(190,2)]:
        for mode in (["rapport","incertitude","histogramme"] if b else ["rapport","histogramme"]):
            width=mm/25.4
            fig,ax=plt.subplots(figsize=(width,width*(0.83 if col==1 else 0.64)),layout="constrained")
            fig.suptitle(title,fontsize=9 if col==1 else 11)
            if mode=="histogramme":
                if values.size:
                    ax.hist(values,bins=c["hist_classes"],color="#555555")
                    ax.axvline(np.median(values),color="#b5371f",label=tr("Médiane"))
                    if p["seuil"] is not None:
                        ax.axvline(p["seuil"],color="black",ls="--",lw=1,label=tr("Seuil"))
                    ax.legend(frameon=False,fontsize=7)
                else:
                    ax.text(.5,.5,tr("Aucun pixel valide"),transform=ax.transAxes,ha="center")
                ax.set(xlabel=label+tr(" (coups / coups)" if b else " (unités arbitraires)"),ylabel=tr("Pixels valides"))
            else:
                a = r if mode=="rapport" else np.where(ok,out["u"],np.nan)
                mx = vmax if mode=="rapport" else (float(np.nanmax(a)) if ok.any() else 1.)
                cmap=mpl.colormaps["cividis"].with_extremes(bad="#d0d0d0")
                im=ax.imshow(a,cmap=cmap,vmin=0,vmax=mx,interpolation="nearest")
                ax.set_axis_off()
                cb=fig.colorbar(im,ax=ax,shrink=.83,extend="max" if np.any(a>mx) else "neither",pad=.035)
                cb.set_label(label if mode=="rapport" else label_u)
                ax.set_title(tr("Gris = exclu   ·   {} valides").format(f"{ok.mean():.1%}"),fontsize=8)
                if c["pixel_um"]:
                    echelle(ax,a.shape[1],a.shape[0],c["pixel_um"]*c["bloc"])
            export(fig,str(base)+f"_{tr(mode)}_{col}col")
    return dict(max_affichage=vmax,n_hors_echelle=int(np.sum(values>vmax)))


def run(cfg):
    src=chemin(cfg)
    c=config(json.loads(src.read_text(encoding="utf-8-sig")))
    level=c["niveau"]
    trace=dict(config=c,source=str(src.relative_to(ROOT)),date=datetime.now().astimezone().isoformat(),
               versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                             matplotlib=mpl.__version__,Pillow=PIL.__version__),
               police=FONT,sha256={},alertes=[],rapports={},regle=tr(RULE))
    warn=trace["alertes"].append
    if level=="B" and not all(c["verification"][k] for k in CONTROLES[:4]):
        warn(tr("Modèle de comptage non attesté. Incertitudes et masque exploratoires uniquement."))
    def read(name,kind,canal=None):
        path=chemin(name)
        if SYN in str(path.relative_to(ROOT)).upper() and not c["synthetique"]:
            raise ValueError(tr("Déclarer synthetique=true"))
        trace["sha256"][name]=empreinte(path)
        a=lire(path,kind,canal,c["separateur"])
        if kind=="B" and np.any(a==65535):
            warn(tr("{} : 65535 coups, saturation possible").format(name))
        return a
    maps=c["cartes"]
    raw={k:read(m["fichier"],level,m["canal"]) for k,m in maps.items()}
    bg={k:read(m["fond"],"B") for k,m in maps.items() if m["fond"]}
    if level=="B" and len(set(trace["sha256"].values()))!=len(raw)+len(bg):
        raise ValueError(tr("Comptages ou fonds réutilisés à l'identique, indépendance à vérifier"))
    roi=read(c["matrice"],"ROI") if c["matrice"] else None
    if roi is None:
        warn(tr("Aucune ROI de matrice, médiane de matrice indéterminée"))
    shape=next(iter(raw.values())).shape
    if any(a.shape!=shape for a in list(raw.values())+list(bg.values())+([] if roi is None else [roi])):
        raise ValueError(tr("Dimensions incompatibles"))
    frame,slices=intersection(shape,{k:m["dy_dx"] for k,m in maps.items()})
    b=c["bloc"]
    trace["forme_source"]=shape
    trace["cadre_yx"]=[[s.start,s.stop] for s in frame]
    trace["reste_bas_droite"]=[(s.stop-s.start)%b for s in frame]
    if roi is not None:
        roi=bloc(roi[frame],b)==b*b
    data={}
    for k,m in maps.items():
        sl=slices[k]
        data[k]=prepare(raw[k][sl],level,b,c["sigma"],bg[k][sl] if k in bg else None,m["facteur"])
        if k not in bg:
            warn(k+tr(" : aucun fond retiré par cet outil. Le continuum peut biaiser le rapport, surtout aux faibles signaux."))
    prefix=SYN+"_" if c["synthetique"] else ""
    target=chemin(prefix+tr("resultats_")+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    target.mkdir()
    rows=[]
    for p in c["rapports"]:
        x,y=p["x"],p["y"]
        name=x+tr("_sur_")+y
        base=target/(prefix+name)
        shift=phase(raw[y],raw[x])
        residual=phase(raw[y][slices[y]],raw[x][slices[x]])
        if residual is None or residual["dy_dx"]!=[0,0]:
            warn(name+tr(" : alignement à contrôler (estimation indicative, aucun décalage automatique)"))
        out=rapport(data[x],data[y],c["min_effectif"],c["max_relatif"])
        s=stats(out,roi,p["seuil"])
        if roi is not None and s["n_matrice_valides"]<s["n_matrice"]:
            warn(name+tr(" : fraction de matrice valide {}. La sélection peut biaiser la médiane et les fractions.").format(f"{s['couverture_matrice']:.2%}"))
        if roi is not None and not s["n_matrice_valides"]:
            warn(name+tr(" : aucune donnée de matrice exploitable"))
        if not s["n_valides"]:
            warn(name+tr(" : aucun pixel valide"))
        rows.append(dict(nature=tr(SYN if c["synthetique"] else "entrée utilisateur"),niveau=level,rapport=name,**s))
        if roi is not None:
            out["matrice"]=roi
        np.savez_compressed(str(base)+".npz",**out)
        view=figures(base,out,c,p)
        trace["rapports"][name]=dict(translation_x_vers_y=shift,residuel=residual,**view,**s)
    with (target/(prefix+tr("statistiques")+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
        rows=colonnes(rows)
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)
    for path in [Path(__file__),ROOT/"calculs.py",ROOT/"langue.py"]:
        trace["sha256"][path.name]=empreinte(path)
    trace["figures"]=sorted(f.name for f in target.iterdir() if f.suffix in (".pdf",".png"))
    trace["style"]=dict(largeurs_mm=[90,190],palette="cividis",dpi=450,masque="#d0d0d0")
    (target/(prefix+"trace.json")).write_text(json.dumps(trace,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf8")
    msg=[(tr(SYN)+" · " if c["synthetique"] else "")+tr("Niveau ")+level+tr(" qualitatif" if level=="A" else " coups, sans conversion en concentration"),
         tr("Bloc {}, sigma {} px de sortie").format(b,c["sigma"]),
         ("Y>0" if level=="A" else tr("X,Y>0, N_eff ≥ {} sur chaque voie, u/R ≤ {}").format(c["min_effectif"],c["max_relatif"])),
         tr(RULE),tr("Vérifier manuellement le recalage. Absorption, fluorescence et recouvrements de raies non corrigés."),
         *trace["alertes"]]
    (target/(prefix+tr("controle")+".txt")).write_text("\n".join(msg),encoding="utf8")
    print(target,"\n"+"\n".join(msg))
    return target


if __name__=="__main__":
    parser=argparse.ArgumentParser(description="EDX RatioNaut: ratio maps from two element maps")
    parser.add_argument("configuration",help="JSON file inside the project folder")
    parser.add_argument("--lang",choices=["en","fr"],default="en",help="language of the figures and messages")
    args=parser.parse_args()
    choisir(args.lang)
    try:
        run(args.configuration)
    except (OSError,ValueError,TypeError,KeyError) as err:
        parser.error(str(err))

