"""Rapports EDX. Grilles [ligne, colonne]. Les variances supposent des coups indépendants."""
import numpy as np
from scipy.ndimage import convolve1d
from langue import tr


def phase(reference, mobile):
    """Translation circulaire indicative à appliquer à mobile. Aucun recalage automatique."""
    h, w = reference.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    def fourier(a):
        return np.fft.fft2((a - np.mean(a)) * win)
    z = fourier(reference) * fourier(mobile).conj()
    if not np.abs(z).max():
        return None
    r = np.fft.ifft2(z / np.maximum(np.abs(z), np.abs(z).max()*1e-12)).real
    p = np.unravel_index(r.argmax(), r.shape)
    return dict(dy_dx=[int((a+n//2)%n-n//2) for a,n in zip(p,r.shape)],
                pic_sur_rms=float(r.max()/np.sqrt(np.mean(r**2))))


def intersection(shape, shifts):
    """Découpe commune sans remplissage ni rééchantillonnage."""
    offsets = np.array(list(shifts.values())+[[0,0]])
    if offsets.shape != (len(shifts)+1,2) or offsets.dtype.kind not in "iu":
        raise ValueError(tr("Décalages [dy,dx] entiers requis"))
    start = offsets.max(0)
    end = np.array(shape)+offsets.min(0)
    if np.any(end <= start):
        raise ValueError(tr("Aucun recouvrement"))
    def region(d):
        return tuple(slice(int(a),int(b)) for a,b in zip(start-d,end-d))
    return region(np.zeros(2,dtype=int)), {k:region(d) for k,d in shifts.items()}


def bloc(a, b):
    """Sommes, rognage en bas et à droite."""
    h,w = np.array(a.shape)//b
    if min(h,w)<1:
        raise ValueError(tr("Bloc trop grand"))
    return a[:h*b,:w*b].reshape(h,b,w,b).sum((1,3),dtype=float)


def filtre(a, v, sigma):
    if not sigma:
        return a,v
    n = int(np.ceil(4*sigma))
    k = np.exp(-0.5*(np.arange(-n,n+1)/sigma)**2)
    k /= k.sum()
    def conv(m, weights):
        t = convolve1d(m, weights, axis=0, mode="constant")
        return convolve1d(t, weights, axis=1, mode="constant")
    norm = conv(np.ones_like(a,dtype=float),k)
    return conv(a.astype(float),k)/norm, None if v is None else conv(v.astype(float),k*k)/norm**2


def prepare(raw, niveau, b, sigma, fond=None, facteur=None):
    a = bloc(raw,b)
    if niveau=="A":
        if fond is not None:
            raise ValueError(tr("Fond interdit sur une image"))
        return filtre(a/b**2,None,sigma)
    v = a.copy()
    if fond is not None:
        f = bloc(fond,b)
        v += facteur**2*f
        a -= facteur*f
    return filtre(a,v,sigma)


def division(a,b):
    return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b>0)


def rapport(X,Y,minimum,limite):
    """Codes binaires cumulables. NaN pour un rapport indéfini ou un signal net négatif."""
    x,vx = X
    y,vy = Y
    code = (y<=0).astype(np.uint8)
    r = division(x,y)
    out = dict(x=x,y=y,ratio=r,code=code)
    if vx is not None:
        code[x<=0] |= 2
        r[x<0] = np.nan
        nx,ny = division(x**2,vx),division(y**2,vy)
        nx[x<=0],ny[y<=0] = 0,0
        code[nx<minimum] |= 4
        code[ny<minimum] |= 8
        u = np.sqrt(division(vx+r*r*vy,y*y))
        u[x<=0] = np.nan
        rel = division(u,r)
        code[rel>limite] |= 16
        out.update(var_x=vx,var_y=vy,n_eff_x=nx,n_eff_y=ny,u=u,u_rel=rel)
    out["valide"] = code==0
    out["ratio_masque"] = np.where(code==0,r,np.nan)
    return out


def stats(out,roi,seuil):
    ok = out["valide"]
    r = out["ratio"]
    m = ok & roi if roi is not None else np.zeros_like(ok)
    n = int(ok.sum())
    s = dict(n_total=ok.size,n_valides=n,fraction_valide=n/ok.size,
             mediane_globale=float(np.median(r[ok])) if n else None,
             n_matrice_valides=int(m.sum()) if roi is not None else None,
             mediane_matrice=float(np.median(r[m])) if m.any() else None,seuil=seuil)
    s["n_matrice"]=int(roi.sum()) if roi is not None else None
    s["couverture_matrice"]=float(m.sum()/roi.sum()) if s["n_matrice"] else None
    before=np.isfinite(r)
    if roi is not None:
        before &= roi
    s["mediane_matrice_avant_masque"]=float(np.median(r[before])) if roi is not None and before.any() else None
    if seuil is not None:
        p = int(np.sum(ok & (r>seuil)))
        s.update(n_enrichis=p,fraction_parmi_valides=p/n if n else None,
                 fraction_detectee_champ=p/ok.size)
    for k in (1,2,4,8,16):
        s[f"n_code_{k}"] = int(np.count_nonzero(out["code"]&k))
    return s

