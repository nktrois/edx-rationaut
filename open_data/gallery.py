"""Rebuild the README and docs/open_data.md figures and the animation. The report screenshot is separate.

Inputs: synthetic generator and three pinned CC BY 4.0 Zenodo files.
The 8 x 8 display tiles, 16 x 16 checks, annotation ranges and palette
are presentation choices. Nothing is fitted to the experimental images.
See docs/open_data.md for sources, author credits, transformations and limitations.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edx import ROOT, np, plt, mpl, lire, Image
from calculs import filtre, prepare, rapport
import langue
from open_data.external import DATA, acquire, normalized, alloy, FILES

DOC = ROOT / "gallery_output"
RED = "#b5371f"
INK = "#202624"
GRAY = "#555c58"
mpl.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK,
                     "axes.titlesize": 12, "xtick.labelsize": 10, "ytick.labelsize": 10,
                     "axes.spines.left": False, "axes.spines.bottom": False})



def say(en, fr):
    return en if langue.ACTIVE=="en" else fr


def num(text):
    return say(text, text.replace(".", ","))


def ticks_text(ticks):
    digits=max(len(f"{t:g}".partition(".")[2]) for t in ticks)
    return [num(f"{t:.{digits}f}").replace("-", "−") for t in ticks]


def save(fig, name, credit):
    name=say(name, name.replace(".png", ".fr.png"))
    fig.text(.028, .038, credit, fontsize=9, color=GRAY)
    fig.savefig(DOC/name, dpi=160, facecolor="white", metadata={"Description":credit})
    plt.close(fig)


def band(fig, box, top, ticks, cmap="cividis", vmin=0):
    ax=fig.add_axes(box)
    ax.imshow(np.linspace(vmin,top,512)[None,:], aspect="auto",cmap=cmap,
              extent=(vmin,top,0,1),vmin=vmin,vmax=top)
    ax.set_yticks([])
    ax.set_xticks(ticks,ticks_text(ticks))
    ax.tick_params(length=0,pad=4)


def triplet(arrays,labels,spans,out,heading,source):
    fig=plt.figure(figsize=(12,4.35))
    fig.text(.028,.90,heading,fontsize=16,weight="bold")
    for j,(a,name,(lo,hi,ticks)) in enumerate(zip(arrays,labels,spans)):
        left=.028+.322*j
        ax=fig.add_axes([left,.255,.299,.48])
        ax.set_axis_off()
        ax.imshow(a,interpolation="nearest",cmap=mpl.colormaps["cividis"].with_extremes(bad="#d0d0d0"),vmin=lo,vmax=hi)
        fig.text(left,.785,name,fontsize=12,weight="bold")
        band(fig,[left+.01,.185,.275,.023],hi,ticks,vmin=lo)
    save(fig,out,source)


def zhang():
    table=np.loadtxt(DATA/"maps.csv",delimiter=",",skiprows=1)
    o,fe=[table[:,k].reshape(266,495) for k in (10,5)]
    out=rapport(prepare(o,"A",1,0),prepare(fe,"A",1,0),10,.35)
    np.testing.assert_allclose(np.median(out["ratio"]),.06118760393,rtol=1e-8)
    triplet([o,fe,out["ratio"]],["01    O   ·   "+say("normalized","normalisé"),"02    Fe   ·   "+say("normalized","normalisé"),"03    O / Fe   ·   "+say("ratio","rapport")],
            [(0,32,[0,8,16,24,32]),(0,100,[0,25,50,75,100]),(0,.65,[0,.15,.3,.45,.65])],
            "zenodo-ratio.png",say("From two exported signals to a ratio   /   495 × 266 pixels","De deux signaux exportés à un rapport   /   495 × 266 pixels"),
            say("Q. Zhang et al. (2025)   ·   Zenodo 17748462   ·   CC BY 4.0   /   Derived maps, no smoothing. Input rows sum to ≈100. No count inference.","Q. Zhang et al. (2025)   ·   Zenodo 17748462   ·   CC BY 4.0   /   Cartes dérivées, sans lissage. Lignes normalisées à ≈100, pas des coups."))


def coverage(metrics):
    fig=plt.figure(figsize=(12,4.45))
    fig.text(.028,.90,say("Where is Al / Ni defined?   /   Rendered images","Où Al / Ni est-il défini ?   /   Images exportées"),fontsize=16,weight="bold")
    for j,name in enumerate(["Fast","Slow"]):
        a=lire(DATA/(name+"Ni.png"),"A","G")
        mask=a>0
        pct=100*mask.mean()
        np.testing.assert_allclose(pct,100*metrics[name]["A_Al_Ni"]["fraction_valide"])
        # Preserve partial edge tiles for visualisation only.
        def aggregate(x):
            return np.add.reduceat(np.add.reduceat(x.astype(float),np.arange(0,x.shape[0],8),axis=0),
                                   np.arange(0,x.shape[1],8),axis=1)
        display=100*aggregate(mask)/aggregate(np.ones_like(mask))
        x=.028+.485*j
        ax=fig.add_axes([x,.345,.455,.45])
        ax.set_axis_off()
        ax.imshow(display,cmap="cividis",interpolation="nearest",vmin=0,vmax=100)
        fig.text(x,.806,say(name,{"Fast":"Rapide","Slow":"Lente"}[name])+"   /   "+str(a.shape[1])+" × "+str(a.shape[0])+" px",fontsize=12,weight="bold")
        fig.text(x+.455,.806,say(f"{pct:.2f}%  defined",num(f"{pct:.2f} %  définis")),fontsize=12,ha="right",color=RED,weight="bold")
    fig.text(.028,.217,say("Pixels with nonzero Ni per 8 × 8 tile (%)","Pixels avec Ni non nul, par bloc de 8 × 8 (%)"),fontsize=11)
    band(fig,[.412,.228,.548,.032],100,[0,25,50,75,100])
    save(fig,"zenodo-coverage.png",say("J. Donoghue et al. (2025)   ·   Battery Imaging Library   ·   Zenodo 17167544 & 17167545   ·   CC BY 4.0   /   Derived coverage, different grids.","J. Donoghue et al. (2025)   ·   Battery Imaging Library   ·   Zenodo 17167544 et 17167545   ·   CC BY 4.0   /   Couverture calculée, grilles différentes."))


def prediction(metrics):
    fig=plt.figure(figsize=(12,4.95))
    fig.text(.028,.91,say("Does the local band ratio predict held-out events?","Le rapport local prédit-il les coups mis de côté ?"),fontsize=16,weight="bold")
    fig.text(.028,.839,say("Bands 124 / 191   ·   32 random splits of each field   ·   Positive gain favours the local model","Bandes 124 / 191   ·   32 partages au hasard de chaque champ   ·   Un gain positif favorise le modèle local"),color=GRAY)
    groups=[("Fast",16),("Fast",32),("Slow",8),("Slow",16),("Slow",32)]
    vals=[next(r for r in metrics[name]["held_out_124_191"] if r["block"]==b) for name,b in groups]
    for j,(key,label) in enumerate([("mean_coverage",say("Eligible training area (%)","Surface retenue (%)")),("gain_vs_constant",say("Gain over uniform (nats / event)","Gain sur le modèle uniforme (nats / coup)"))]):
        ax=fig.add_axes([.174+.415*j,.207,.335,.50])
        ax.set_title(label,loc="left",pad=12,weight="bold")
        ax.set_ylim(4.5,-.5)
        ax.set_yticks(range(5),[say(a,{"Fast":"Rapide","Slow":"Lente"}[a])+f"   {b} × {b}" for a,b in groups] if not j else [""]*5)
        ax.tick_params(length=0,pad=6)
        ax.set_xlim((-0.0105,.015) if j else (0,110))
        ticks=[-.01,-.005,0,.005,.01] if j else [0,25,50,75,100]
        ax.set_xticks(ticks,ticks_text(ticks))
        ax.set_axisbelow(True)
        ax.grid(axis="x",c="#e2e5e3",lw=.8)
        ax.axvline(0,color=INK,lw=.9)
        for i,v in enumerate(vals):
            q=v[key]*(1 if j else 100)
            ax.barh(i,q,height=.49,color=RED if j and q>0 else GRAY)
            ax.annotate(num(f"{q:+.5f}" if j else f"{q:.2f}"),(q,i),xytext=(4 if q>=0 else -4,0),
                        textcoords="offset points",va="center",ha="left" if q>=0 else "right",fontsize=10)
    save(fig,"zenodo-prediction.png",say("J. Donoghue et al. (2025)   ·   Zenodo 17167544 & 17167545   ·   CC BY 4.0   /   Derived results. Fast 8 × 8 omitted because no block passed.","J. Donoghue et al. (2025)   ·   Zenodo 17167544 et 17167545   ·   CC BY 4.0   /   Résultats calculés. Rapide 8 × 8 absent : aucun bloc ne passe."))


def simulation():
    # Independent generator in this repository. Do not read user-supplied maps.
    from simulations.simulate import C,G,SEED
    rng=np.random.default_rng(SEED+1)
    images={k:rng.poisson(100*G*C[k]/.78) for k in C}
    def process(s):
        return rapport(prepare(images["Si"],"B",1,s),prepare(images["Fe"],"B",1,s),10,.35)
    raw,smoothed=process(0),process(1)
    print("SYNTHÉTIQUE",raw["valide"].mean(),smoothed["valide"].mean())
    fig=plt.figure(figsize=(12,4.85))
    fig.text(.028,.91,say("SYNTHETIC   /   Si / Fe under a counting mask","SYNTHÉTIQUE   /   Si / Fe avec un masque de comptage"),fontsize=16,weight="bold")
    for i,(r,label) in enumerate([(raw["ratio"],say("01    Ratio before mask","01    Rapport avant masque")),(raw["ratio_masque"],say("02    Mask, no smoothing","02    Masque, sans lissage")),
                                  (smoothed["ratio_masque"],say("03    Mask after smoothing","03    Masque après lissage"))]):
        x=.028+.322*i
        ax=fig.add_axes([x,.247,.299,.535])
        ax.imshow(r,cmap=mpl.colormaps["cividis"].with_extremes(bad="#d0d0d0"),interpolation="nearest",vmin=0,vmax=.45)
        ax.set_axis_off()
        fig.text(x,.808,label,weight="bold")
    band(fig,[.04,.18,.415,.024],.45,[0,.1,.2,.3,.4,.45])
    fig.text(.512,.177,say("Grey = excluded   ·   Display clipped at 0.45","Gris = exclu   ·   Affichage coupé à 0,45"),fontsize=10)
    save(fig,"simulated-mask.png",say("Synthetic counts only   /   Same input in all panels.  N effective ≥ 10 in both channels, u/R ≤ 35%.  Panel 3 uses Gaussian σ = 1 pixel.","Coups simulés   /   Mêmes données partout.  N effectif ≥ 10 sur les deux voies, u/R ≤ 35 %.  Image 3 : lissage gaussien σ = 1 pixel."))


NIGHT = "#15100f"
EMBER = mpl.colors.LinearSegmentedColormap.from_list("ember",["#0b0a0a","#4a1710",RED,"#e8925f","#fff3e2"])
STEEL = mpl.colors.LinearSegmentedColormap.from_list("steel",["#0b0c0c","#3b4340","#7a8480","#c3cac6","#ffffff"])
GLOW = mpl.colors.LinearSegmentedColormap.from_list("glow",["#6b2115",RED,"#e8925f","#fff3e2"]).with_extremes(bad="#2b2422")


def rounded(fig, radius=26):
    """Render a figure as an image with transparent rounded corners, for light and dark pages."""
    fig.canvas.draw()
    img=Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy())
    plt.close(fig)
    h,w=img.height,img.width
    y,x=np.indices((h,w))+.5
    dx=np.maximum(np.maximum(radius-x,x-(w-radius)),0)
    dy=np.maximum(np.maximum(radius-y,y-(h-radius)),0)
    alpha=np.clip(radius+.5-np.hypot(dx,dy),0,1)
    img.putalpha(Image.fromarray((255*alpha).astype("uint8")))
    return img


def division():
    """Nb, Ti, then Nb/Ti on a sintered AlTiNbMoCr alloy. Labels: counts per pixel in 9 x 9 windows chosen by eye."""
    maps=alloy()
    nb,ti=maps["Nb"],maps["Ti"]
    spots=[("A",153,90),("B",45,95),("C",62,26)]
    windows=[np.s_[y-4:y+5,x-4:x+5] for _,x,y in spots]
    values=[[f"{m[w].mean():.1f}" for w in windows] for m in (nb,ti)]
    values.append([f"{nb[w].sum()/ti[w].sum():.1f}" if nb[w].sum()<20*ti[w].sum() else f"{nb[w].sum()/ti[w].sum():.0f}" for w in windows])
    print("division",values,"Mo",[f"{maps['Mo'][w].mean():.1f}" for w in windows])
    out=rapport(prepare(nb.astype(float),"B",1,1.2),prepare(ti.astype(float),"B",1,1.2),10,.35)
    smooth=[filtre(m.astype(float),m.astype(float),1.2)[0] for m in (nb,ti)]
    paint=[EMBER(mpl.colors.Normalize(2,48)(smooth[0])),STEEL(mpl.colors.Normalize(0,10)(smooth[1])),
           EMBER(mpl.colors.LogNorm(.6,80)(np.nan_to_num(out["ratio"],nan=80)))]

    def page(image,k):
        fig=plt.figure(figsize=(9.9,8.6),dpi=125,facecolor=NIGHT)
        ax=fig.add_axes([0,.1,1,.9])
        ax.imshow(image,interpolation="bilinear",aspect="auto")
        ax.set_axis_off()
        if k is not None:
            for (name,x,y),v in zip(spots,values[k]):
                ax.text(x,y,f"{name}   {v}",color="white",fontsize=25,weight="bold",va="center",ha="center",
                        bbox=dict(boxstyle="round,pad=.34",fc=NIGHT,ec="none",alpha=.84))
        for j,(x,t) in enumerate([(.29,"Nb"),(.385,"÷"),(.48,"Ti"),(.575,"="),(.70,"Nb / Ti")]):
            on=k is not None and j==2*k
            fig.text(x,.048,t,color="white" if on else "#85786f",fontsize=25 if on else 21,
                     weight="bold" if on else "normal",ha="center",va="center")
        return rounded(fig)

    frames,times=[],[]
    for k in range(3):
        frames.append(page(paint[k],k))
        times.append([2500,2500,3800][k])
        for t in (.25,.5,.75):
            frames.append(page((1-t)*paint[k]+t*paint[(k+1)%3],None))
            times.append(80)
    frames[0].save(DOC/"division.webp",save_all=True,append_images=frames[1:],duration=times,loop=0,quality=78,method=6)
    Image.fromarray((255*paint[2][:,:,:3]).astype("uint8")).resize((1024,800),Image.BICUBIC).save(DOC/"share-background.png")


def counts():
    """Nb/Ti on the same map: every pixel, then the default counting mask on 2 x 2 and 4 x 4 blocks."""
    maps=alloy()
    nb,ti=maps["Nb"].astype(float),maps["Ti"].astype(float)
    norm=mpl.colors.LogNorm(.6,60)
    fig=plt.figure(figsize=(12,3.75),dpi=125,facecolor=NIGHT)
    for j,b in enumerate((1,2,4)):
        r=rapport(prepare(nb,"B",b,0),prepare(ti,"B",b,0),10,.35)
        a=r["ratio_masque"] if j else np.where(r["ratio"]>0,r["ratio"],np.nan)
        share=100*r["valide"].mean()
        print("counts",b,f"{share:.2f}%")
        left=.025+.3275*j
        ax=fig.add_axes([left,.05,.295,.295*200/256*12/3.75])
        ax.imshow(a,cmap=GLOW,norm=norm,interpolation="nearest",aspect="auto")
        ax.set_axis_off()
        fig.text(left,.89,f"{b} × {b}",color="white",fontsize=22,weight="bold",va="center")
        fig.text(left+.295,.89,f"{share:.0f} %",color="#e8925f",fontsize=22,weight="bold",va="center",ha="right")
    rounded(fig).save(DOC/"counts.png")


if __name__=="__main__":
    DOC.mkdir(exist_ok=True)
    acquire(False)
    normalized()
    metrics=json.loads((DATA/"external_metrics.json").read_text(encoding="utf-8"))
    if metrics['sha256'] != {k:v[-1] for k,v in FILES.items()}:
        raise ValueError('Run open_data/external.py again to rebuild the metrics.')
    for code in ("fr","en"):
        langue.choisir(code)
        zhang()
        coverage(metrics)
        prediction(metrics)
        simulation()
    division()
    counts()
