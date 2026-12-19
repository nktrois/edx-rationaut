"""Vérification finale des sorties SYNTHÉTIQUES et variantes de synthèse en 90 mm."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simulations.simulate import (D, P, path, ROOT, np, plt, export, C, IN, G, T,
                                   csv, json, N, LEVELS, SEED, MODES, DISKS, TH)
from edx import empreinte, Image, SYN
from langue import tr

with path("synthese.csv").open(encoding="utf-8-sig") as f:
    summary=list(csv.DictReader(f))

fig,axes=plt.subplots(3,1,figsize=(90/25.4,6.1),layout="constrained")
fig.suptitle(tr(SYN)+tr("  ·  B  ·  sans bruit"),fontsize=9)
for ax,a,label in zip(axes,[G,G/G,T],["O seul","O/Fe, facteur commun","O/Fe, absorption distincte"]):
    im=ax.imshow(np.where(~IN,a,np.nan),vmin=.3,vmax=1.35,cmap="cividis",interpolation="nearest")
    ax.set_title(tr(label),fontsize=8)
    ax.set_axis_off()
fig.colorbar(im,ax=axes,shrink=.58,label=tr("Signal / référence plane"))
export(fig,path("relief_1col"))

fig,axes=plt.subplots(2,1,figsize=(90/25.4,5.1),layout="constrained")
fig.suptitle(tr(SYN)+tr("  ·  B  ·  Si/Fe  ·  40 champs"),fontsize=9)
for ax,key,title in zip(axes,["petit","couverture"],["Disque 4 px détecté","Matrice exploitable"]):
    for m,color,style in zip(MODES,["black","#555555","#b5371f","#888888","black"],["-","--","-","-.",":"]):
        v=[100*float(r[key]) for r in summary if r["mode"]==m and r["element"]=="Si"]
        ax.plot(LEVELS,v,color=color,ls=style,marker="o",ms=3,label=tr(m))
    ax.set(xscale="log",ylim=(-3,104),ylabel=tr(title)+" (%)",xlabel=tr("Fe nominal (coups / pixel)"))
    ax.set_xticks(LEVELS,labels=list(map(str,LEVELS)))
    ax.grid(axis="y",color=".9")
axes[1].legend(frameon=False,loc="upper left",fontsize=7)
export(fig,path("detection_1col"))

outputs={}
for level in ("A","B"):
    for f in sorted(ROOT.glob(P+tr("resultats_")+"*/"+P+"trace.json"),reverse=True):
        trace=json.loads(f.read_text(encoding="utf8"))
        if trace["config"]["niveau"]!=level or len(trace["rapports"])!=3:
            continue
        if not all(empreinte(ROOT/k)==h for k,h in trace["sha256"].items()):
            continue
        assert len(trace["figures"])==(24 if level=="A" else 36)
        for name in trace["figures"]:
            file=f.parent/name
            assert file.name.startswith(P)
            if file.suffix==".png":
                with Image.open(file) as img:
                    assert abs(img.width/(450/25.4)-(90 if "1col" in name else 190))<.1
                    img.verify()
            else:
                assert file.read_bytes().strip().endswith(b"%%EOF")
        for pair,s in trace["rapports"].items():
            with np.load(f.parent/(P+pair+".npz")) as z:
                assert s["n_valides"]==z["valide"].sum()
                assert np.isfinite(z["ratio_masque"]).sum()==s["n_valides"]
                assert ("u" in z)==(level=="B")
        outputs[level]=f.parent.name
        break
assert len(outputs)==2
assert all(f.name.startswith(P) for f in D.iterdir())
settings=dict(sorties=outputs,graines=list(range(SEED,SEED+5)),disques_y_x_r=DISKS,
              niveaux=LEVELS,repetitions=N,traitements_bloc_sigma=MODES,seuils=TH,
              relief=dict(vmin=.3,vmax=1.35,normalisation="matrice plane",cmap="cividis"),
              detection=dict(element="Si",rayon_px=4,part_min=.5),min_effectif=10,max_relatif=.35,
              graphiques_mm={"_1col":90,"sans_suffixe":190},dpi=450,
              sha256={p.name:empreinte(p) for p in list(ROOT.rglob("*.py"))+list(D.glob("*.csv"))})
path("trace_banc.json").write_text(json.dumps(settings,ensure_ascii=False,indent=2),encoding="utf8")
print("OK",outputs)

