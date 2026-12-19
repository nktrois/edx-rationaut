"""EDX RatioNaut — audit local par champ. Aucun pilotage du microscope."""
import argparse
import csv
import json
from datetime import datetime
from html import escape
from pathlib import Path
from edx import SYN, ROOT, chemin, config, lire, empreinte, np, scipy, PIL, mpl, platform, plt, export
from calculs import bloc, phase, intersection, prepare, rapport, stats
import langue
from langue import choisir, colonnes, tr
from scipy.stats import binom
from matplotlib.colors import ListedColormap

VERSION="1.2.0"


def decision(x,y,t,alpha,m):
    """Deux queues exactes sous le seuil nul t, correction sur m blocs de tous les rapports."""
    x,y=np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if x.shape!=y.shape or not np.isfinite(t) or t<=0 or not 0<alpha<1 or m<1:
        raise ValueError(tr("Conditions du test incorrectes"))
    if any(not np.isfinite(a).all() or (a<0).any() or (a!=np.floor(a)).any() for a in (x,y)):
        raise ValueError(tr("Coups entiers non négatifs requis"))
    n=x+y
    q=t/(1+t)
    haut=binom.sf(x-1,n,q)
    bas=binom.cdf(x,n,q)
    limite=alpha/(2*m)
    d=np.zeros(x.shape,dtype=np.int8)
    d[(haut<=limite)&(n>0)]=1
    d[(bas<=limite)&(n>0)]=-1
    return d,np.minimum(1.,np.minimum(haut,bas)*(2*m))


def avis(f,minimum,cible):
    if f==0:
        return tr("Aucune zone valide")
    if f<minimum:
        return tr("Couverture faible")
    if f<cible:
        return tr("Couverture partielle")
    return tr("Couverture étendue")


def pct(x):
    return "—" if x is None else f"{100*x:.2f} %".replace(".","," if langue.ACTIVE=="fr" else ".")


def dessin(dest,nom,d,syn,pixel,seuil,b):
    from edx import echelle
    for mm,col in [(90,1),(190,2)]:
        fig,ax=plt.subplots(figsize=(mm/25.4,mm*.81/25.4),layout="constrained")
        fig.suptitle((tr(SYN)+"  ·  " if syn else "")+"B  ·  "+nom.replace(tr("_sur_"),"/"),fontsize=9)
        cm=ListedColormap(["#303030","#d0d0d0","#b5371f"])
        ax.imshow(d,cmap=cm,vmin=-1.5,vmax=1.5,interpolation="nearest")
        ax.set_axis_off()
        ax.set_title(tr("Seuil {:g} · blocs {} × {} · coups sans lissage\nNoir < seuil   ·   Gris indécis   ·   Rouge > seuil").format(seuil,b,b),fontsize=8)
        if pixel:
            echelle(ax,d.shape[1],d.shape[0],pixel)
        export(fig,str(dest)+f"_{col}col")


def attestations(c):
    return [k for k,value in c["verification"].items() if not value]


def audit(src,c,dst,prefix,rules):
    level=c["niveau"]
    b=c["bloc"]
    maps=c["cartes"]
    sha={}
    def read(name,kind,canal=None):
        path=chemin(name)
        if not c["synthetique"] and SYN in str(path.relative_to(ROOT)).upper():
            raise ValueError(tr("Étiquetage SYNTHÉTIQUE requis"))
        h=empreinte(path)
        if kind=="B" and h in sha.values():
            raise ValueError(tr("Fichier B répété, indépendance à contrôler"))
        sha[name]=h
        a=lire(path,kind,canal,c["separateur"])
        if empreinte(path)!=h:
            raise ValueError(tr("Export en cours d'écriture, reprendre sur un instantané fermé"))
        return a
    raw={k:read(m["fichier"],level,m["canal"]) for k,m in maps.items()}
    bg={k:read(m["fond"],"B") for k,m in maps.items() if m["fond"]}
    roi=read(c["matrice"],"ROI") if c["matrice"] else None
    shape=next(iter(raw.values())).shape
    if any(a.shape!=shape for a in list(raw.values())+list(bg.values())+([] if roi is None else [roi])):
        raise ValueError(tr("Dimensions incompatibles"))
    frame,slices=intersection(shape,{k:m["dy_dx"] for k,m in maps.items()})
    if roi is not None:
        roi=bloc(roi[frame],b)==b*b
    def plan(k,size,sigma):
        sl=slices[k]
        return prepare(raw[k][sl],level,size,sigma,bg[k][sl] if k in bg else None,maps[k]["facteur"])
    rows=[]
    for p in c["rapports"]:
        x,y=p["x"],p["y"]
        name=x+tr("_sur_")+y
        def compute(size,sigma):
            return rapport(plan(x,size,sigma),plan(y,size,sigma),c["min_effectif"],c["max_relatif"])
        out=compute(b,c["sigma"])
        s=stats(out,roi,p["seuil"])
        ok=out["valide"]
        M=len(c["rapports"])*ok.size*rules["lectures"]
        native=None
        u50=None
        if level=="B":
            if b==1 and not c["sigma"]:
                native=s["fraction_valide"]
            else:
                h,w=ok.shape
                native=float(compute(1,0)["valide"][:h*b,:w*b].mean())
            if ok.any():
                u50=float(np.median(out["u_rel"][ok]))
        checks=[]
        arr=[raw[k][slices[k]] for k in (x,y)]
        corr=phase(arr[1],arr[0])
        if not corr or corr["dy_dx"]!=[0,0]:
            checks.append(tr("Alignement à vérifier sur des repères communs"))
        if any(np.ptp(a)==0 for a in arr):
            checks.append(tr("Canal constant, vérifier signal et export"))
        if np.array_equal(*arr):
            checks.append(tr("Canaux identiques, vérifier la sélection"))
        sat=level=="B" and any(np.any(a==65535) for a in arr+[bg[k] for k in (x,y) if k in bg])
        if sat:
            checks.append(tr("Saturation 16 bits possible, test suspendu"))
        if roi is None or not s["n_matrice"]:
            checks.append(tr("Matrice non évaluée"))
        elif s["couverture_matrice"]<rules["cible"] and level=="B":
            checks.append(tr("Matrice incomplète, risque de sélection"))
        if level=="B" and not all(k in bg for k in (x,y)):
            checks.append(tr("Fond non retiré sur au moins une voie"))
        access=s["fraction_valide"]
        title=avis(access,rules["minimum"],rules["cible"]) if level=="B" else (
            tr("Qualitatif uniquement" if ok.any() else "Aucun rapport défini"))
        if level=="B" and (set(attestations(c))-{"seuil_predefini"} or sat or np.array_equal(*arr) or any(np.ptp(a)==0 for a in arr)):
            title=tr("Diagnostic exploratoire uniquement")
        if level=="A":
            reason=tr("Image, précision inconnue")
        elif sat:
            reason=tr("Saturation possible")
        elif x in bg or y in bg:
            reason=tr("Fond soustrait")
        elif p["seuil"] is None:
            reason=tr("Seuil non défini")
        elif p["seuil"]<=0:
            reason=tr("Seuil positif requis")
        elif attestations(c):
            reason=tr("Hypothèses non attestées : ")+", ".join(attestations(c))
        elif any(np.ptp(a)==0 for a in arr):
            reason=tr("Canal constant à vérifier")
        elif np.array_equal(*arr):
            reason=tr("Voies identiques")
        else:
            reason=""
        high=low=indet=None
        figure=None
        base=dst/(prefix+name)
        if not reason:
            d,padj=decision(bloc(arr[0],b),bloc(arr[1],b),p["seuil"],rules["alpha"],M)
            high,low,indet=[float((d==i).mean()) for i in (1,-1,0)]
            np.savez_compressed(str(base)+"_test.npz",decision=d,p_ajustee=padj,valide_traitement=ok)
            dessin(base,name,d,c["synthetique"],b*c["pixel_um"] if c["pixel_um"] else None,p["seuil"],b)
            figure=base.name+"_1col.png"
        rows.append(dict(champ=str(src.relative_to(ROOT)),niveau=level,rapport=name,avis=title,
                         bloc=b,sigma=c["sigma"],n_blocs=ok.size,
                         fraction_grille_conservee=ok.size*b*b/np.prod(shape).item(),
                         couverture_native=native,couverture_traitee=access if level=="B" else None,
                         fraction_definie_A=access if level=="A" else None,
                         couverture_matrice=s["couverture_matrice"] if level=="B" else None,
                         mediane_u_rel_valides=u50,seuil=p["seuil"],M=M,au_dessus=high,
                         en_dessous=low,indecis=indet,test_suspendu=reason,figure=figure,
                         decalage_indicatif=corr,alertes=" · ".join(checks)))
    return rows,sha


def page(rows,errors,syn,rules):
    label=tr(SYN)+" · " if syn else ""
    html=f'<!doctype html><html lang="{langue.ACTIVE}">'+"""<meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
    <title>EDX RatioNaut</title><style>
    body{font:16px/1.5 Arial,sans-serif;max-width:1020px;margin:3em auto;padding:0 1em;color:#202020}
    h1{font-size:2.2em;margin-bottom:0} h2{margin:0 0 .25em;font-size:1.15em}
    small{color:#555;overflow-wrap:anywhere} b, a{color:#b5371f}
    article{border-top:1px solid #999;margin-top:1.4em;padding:1em 0;display:flow-root;break-inside:avoid}
    img{float:right;width:35%;margin-left:1em} p{margin:.5em 0}
    @media(max-width:640px){img{float:none;width:100%;margin:0}}
    </style>"""
    html+=f"<h1>{label}EDX RatioNaut</h1><p>"+tr("{} rapports · {} erreurs de lecture").format(len(rows),len(errors))+"</p>"
    html+=tr("""<p><strong>La couverture mesure la surface qui passe les critères de comptage.</strong>
    Une forte couverture ne garantit ni la qualité du recalage ni une composition exacte.
    En A, seule la lecture qualitative est disponible. En B, vérifier les spectres, le fond,
    la saturation, le relief et les conditions d’acquisition avant interprétation.</p>""")
    html+="<p>"+tr("Décisions sur les coups par bloc avant lissage et avant masque. Sous hypothèses attestées, borne du risque de fausse décision de {} par champ sous les hypothèses du modèle, pour les seuils fixés à l’avance et jusqu’à {} lecture(s) planifiée(s) par champ. Cliquer sur une carte pour l’ouvrir.").format(pct(rules["alpha"]),rules.get("lectures",1))+"</p>"
    for e in errors:
        html+="<p><b>"+tr("Erreur")+"</b> "+escape(e)+"</p>"
    for r in rows:
        html+="<article>"
        if r["figure"]:
            f=escape(r["figure"])
            html+=f'<a href="{f}"><img alt="{tr("Décision sous le modèle de comptage")}" src="{f}"></a>'
        html+=f"<small>{label}{escape(r['champ'])} · {r['niveau']} · {tr('bloc')} {r['bloc']} · σ {r['sigma']}</small>"
        html+=f"<h2>{r['rapport'].replace(tr('_sur_'),'/')} · {r['avis']}</h2>"
        if r["niveau"]=="B":
            html+=f"""<p>{tr('Couverture native {} → après traitement <b>{}</b>').format(pct(r['couverture_native']),pct(r['couverture_traitee']))}
            <br>{tr('Matrice exploitable {}').format(pct(r['couverture_matrice']))}
            <br>{tr('Incertitude relative médiane sur les seuls valides {}').format(pct(r['mediane_u_rel_valides']))}</p>"""
        else:
            html+="<p>"+tr("Rapport calculable sur {} des pixels. Précision inconnue.").format(pct(r["fraction_definie_A"]))+"</p>"
        if r["test_suspendu"]:
            html+="<p>"+tr("Test indisponible · ")+escape(r["test_suspendu"])+"</p>"
        else:
            html+=f"""<p>{tr('Seuil {} · au-dessus {} · au-dessous {}').format(r['seuil'],pct(r['au_dessus']),pct(r['en_dessous']))}
            <br><strong>{tr('Indécis {}').format(pct(r['indecis']))}</strong></p>"""
        html+=f"<small>{tr('Grille conservée {}').format(pct(r['fraction_grille_conservee']))} · {escape(r['alertes'])}</small></article>"
    return html+"</html>"


def lot(inputs,minimum=.5,cible=.9,alpha=.05,lectures=1):
    if type(lectures) is not int or lectures<1:
        raise ValueError(tr("Nombre de lectures entier positif requis"))
    if not (0<minimum<cible<=1 and 0<alpha<1):
        raise ValueError(tr("Exiger 0 < minimum < cible ≤ 1 et 0 < alpha < 1"))
    rules=dict(minimum=minimum,cible=cible,alpha=alpha,lectures=lectures)
    files=[]
    for arg in inputs:
        p=chemin(arg)
        files.extend(sorted(p.glob("*.json")) if p.is_dir() else [p])
    if not files:
        raise ValueError(tr("Aucune configuration JSON"))
    batches={}
    for i,src in enumerate(dict.fromkeys(files),1):
        syn=SYN in str(src.relative_to(ROOT)).upper()
        err=None
        try:
            src=chemin(src)
            obj=json.loads(src.read_text(encoding="utf-8-sig"))
            syn=syn or (isinstance(obj,dict) and obj.get("synthetique") is True)
            c=config(obj)
            if syn!=c["synthetique"]:
                raise ValueError(tr("Marquage SYNTHÉTIQUE incohérent"))
        except (ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
            err=str(exc)
        pre=SYN+"_" if syn else ""
        if syn not in batches:
            dst=chemin(pre+"EDX_RatioNaut_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
            dst.mkdir()
            batches[syn]=(dst,[],[],[])
        dst,rows,errors,sources=batches[syn]
        try:
            if err is not None:
                raise ValueError(err)
            items,sha=audit(src,c,dst,pre+f"{i:03d}_",rules)
            rows.extend(items)
            sources.append(dict(fichier=str(src.relative_to(ROOT)),parametres=c,sha256=sha))
        except (ValueError,TypeError,KeyError,OSError,AttributeError,OverflowError) as exc:
            errors.append(f"{src.name} — {exc}")
    for syn,(dst,rows,errors,sources) in batches.items():
        pre=SYN+"_" if syn else ""
        trace=dict(logiciel='EDX RatioNaut',version=VERSION,synthetique=syn,regles=rules,rapports=rows,sources=sources,erreurs=errors,
                   logiciels=[platform.python_version(),np.__version__,scipy.__version__,mpl.__version__,PIL.__version__],
                   scripts={p:empreinte(ROOT/p) for p in ["audit.py","edx.py","calculs.py","langue.py"]})
        (dst/(pre+"trace.json")).write_text(json.dumps(trace,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf8")
        (dst/(pre+tr("bilan")+".html")).write_text(page(rows,errors,syn,rules),encoding="utf8")
        if rows:
            with (dst/(pre+tr("bilan")+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
                w=csv.DictWriter(f,fieldnames=colonnes(rows)[0].keys())
                w.writeheader()
                w.writerows(colonnes(rows))
        print(dst/(pre+tr("bilan")+".html"),tr("{} rapports {} erreurs").format(len(rows),len(errors)))
        for e in errors:
            print(e)
    return batches


def main():
    cli=argparse.ArgumentParser(description="EDX RatioNaut: report on what each ratio map is worth")
    cli.add_argument("entrees",nargs="+",help="JSON files, or folders that only hold configurations")
    cli.add_argument("--minimum",type=float,default=.50,help="usable share below which a map is flagged")
    cli.add_argument("--cible","--target",type=float,default=.90,help="usable share regarded as extensive")
    cli.add_argument("--alpha",type=float,default=.05,help="maximum risk of a false decision per field")
    cli.add_argument("--lectures","--readings",type=int,default=1,help="planned number of readings of the same field")
    cli.add_argument("--lang",choices=["en","fr"],default="en",help="language of the report and figures")
    args=cli.parse_args()
    choisir(args.lang)
    try:
        results=lot(args.entrees,args.minimum,args.cible,args.alpha,args.lectures)
    except (OSError,ValueError) as exc:
        cli.error(str(exc))
    if any(v[2] for v in results.values()):
        raise SystemExit(1)



if __name__=="__main__":
    main()
