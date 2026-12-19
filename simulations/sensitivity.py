"""Complément SYNTHÉTIQUE. Sensibilité à la sélection et à l'absorption."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simulations.simulate import C, G, T, FAR, SEED, analyse, np, table, IN

def controle():
    rng=np.random.default_rng(SEED+3)
    rows=[]
    for elem,threshold,sigma in [("Cr",.45,0),("Si",.03,1)]:
        for count in (20,50,100,200):
            trials=[]
            for _ in range(100):
                y=rng.poisson(count*G*C["Fe"]/.78)
                x=rng.poisson(count*G*C[elem]/.78)
                out=analyse(x,y,1,sigma)
                r=out["ratio"][FAR]
                valid=out["valide"][FAR]
                fp=r>threshold
                trials.append([valid.mean(),fp.mean(),(fp & valid).mean(),np.nanmedian(r),
                               np.median(r[valid]) if valid.any() else np.nan])
            v=np.array(trials)
            means=np.nanmean(v,axis=0)
            rows.append(dict(element=elem,seuil=threshold,sigma=sigma,Fe=count,
                couverture=means[0],fp_avant=means[1],fp_apres=means[2],fp_par_valide=means[2]/means[0],
                mediane_avant=means[3],mediane_apres=means[4],vrai=float(C[elem][0,0]/.78),
                sd_difference_fp=np.std(v[:,1]-v[:,2],ddof=1)))
    table("selection",rows)


def absorption():
    rng=np.random.default_rng(SEED+4)
    rows=[]
    for count in (20,100,500):
        for label,t in [("commun",1.),("differentiel",T)]:
            v=[]
            for _ in range(40):
                y=rng.poisson(count*G*C["Fe"]/.78)
                x=rng.poisson(count*G*C["O"]*t/.78)
                out=analyse(x,y,1,1)
                ok=out["valide"] & FAR
                z=out["ratio"][ok]/(.025/.78)
                hit=out["valide"] & (out["ratio"]>.18)
                v.append([ok.sum()/FAR.sum(),np.mean(z)-1,np.std(z)/np.mean(z),hit[IN].mean()])
            m=np.mean(v,0)
            rows.append(dict(Fe=count,transmission=label,couverture=m[0],biais=m[1],cv=m[2],rappel=m[3]))
    table("absorption_bruitee",rows)


if __name__=="__main__":
    controle()
    absorption()

