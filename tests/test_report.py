"""Vérification SYNTHÉTIQUE du triage EDX RatioNaut."""
import unittest
from audit import avis, decision, bloc, np, page
from simulations.simulate import C, G, IN, SEED, table
from scipy.stats import binomtest


class Pif(unittest.TestCase):
    def test_precision(self):
        self.assertEqual(avis(0,.5,.9),"No valid area")
        self.assertEqual(avis(.5,.5,.9),"Partial coverage")
        self.assertEqual(avis(.9,.5,.9),"Wide coverage")

    def test_exact(self):
        x=np.array([0,5,50,5])
        y=np.array([0,50,5,5])
        d,p=decision(x,y,1.,.05,4)
        np.testing.assert_array_equal(d,[0,-1,1,0])
        self.assertAlmostEqual(p[1],8*binomtest(5,55,.5,alternative="less").pvalue,places=15)
        self.assertEqual(p[0],1)

    def test_multiplicite(self):
        x,y=np.array([10]),np.array([0])
        self.assertEqual(decision(x,y,1.,.05,1)[0][0],1)
        self.assertEqual(decision(x,y,1.,.05,1000)[0][0],0)

    def test_symetrie(self):
        x,y=np.array([1,60,8]),np.array([80,4,9])
        np.testing.assert_array_equal(decision(x,y,.5,.05,3)[0],-decision(y,x,2,.05,3)[0])

    def test_confidentialite(self):
        h=page([],["<test>"],False,dict(alpha=.05))
        self.assertIn("&lt;test&gt;",h)
        self.assertNotIn("https:",h)


def controle():
    rng=np.random.default_rng(SEED+5)
    x=rng.poisson(25,(2000,256))
    y=rng.poisson(100,(2000,256))
    d,p=decision(x,y,.25,.05,256)
    n=int(np.sum((d!=0).any(1)))
    ci=binomtest(n,2000).proportion_ci()
    table("erreur_champ",[dict(champs=2000,fausses_decisions=n,taux=n/2000,bas=ci.low,haut=ci.high)])
    print(n,"champs sur 2000",ci)
    data={b:[] for b in (1,2,4,8)}
    for _ in range(40):
        x=rng.poisson(100*C["Si"]*G/.78)
        y=rng.poisson(100*C["Fe"]*G/.78)
        for b,v in data.items():
            a=bloc(x,b)
            z=bloc(y,b)
            d,p=decision(a,z,.10,.05,3*a.size)
            frac=bloc(IN,b)/(b*b)
            mix=(frac>0)&(frac<1)
            truth=bloc(C["Si"]*G,b)/bloc(C["Fe"]*G,b)
            v.append([(d==0).mean(),(d[frac==1]>0).mean(),(d[frac==0]<0).mean(),
                      mix.mean(),float(np.any(d*(truth-.10)<0))])
    rows=[]
    for b,v in data.items():
        avg=np.mean(v,0)
        rows.append(dict(bloc=b,indecis=avg[0],inclusion_confirmee_blocs_purs=avg[1],
                         matrice_confirmee_blocs_purs=avg[2],blocs_mixtes=avg[3],champs_erreur=avg[4]))
        print(b,avg)
    table("precision_bloc",rows)


if __name__=="__main__":
    controle()
    unittest.main(verbosity=2)

