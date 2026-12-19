"""SYNTHÉTIQUE. Stress tests at the ratio boundary. Independent fields, no microscope data."""
from audit import decision, np, config, attestations
from scipy.stats import binomtest
import unittest


def failure_modes():
    rng=np.random.default_rng(637901)
    rows=[]
    for mode in ("independent","common_factor","differential_gain","duplicate_events"):
        total=0
        for _ in range(20):
            shape=(100,256)
            factor=rng.uniform(.25,1.75,shape) if mode=="common_factor" else 1.
            gain=rng.gamma(10.,.1,shape) if mode=="differential_gain" else 1.
            dup=2 if mode=="duplicate_events" else 1
            x=dup*rng.poisson(25*factor*gain/dup,size=shape)
            y=dup*rng.poisson(100*factor/dup,size=shape)
            calls,_=decision(x,y,.25,.05,256)
            total+=int((calls!=0).any(1).sum())
        interval=binomtest(total,2000).proportion_ci()
        rows.append((mode,total,total/2000,interval.low,interval.high))
    return rows


class Checks(unittest.TestCase):
    def test_default_no_confirmation(self):
        c=config(dict(niveau="B",cartes={"x":{"fichier":"x"},"y":{"fichier":"y"}},
                      rapports=[dict(x="x",y="y",seuil=.25)]))
        self.assertEqual(len(attestations(c)),5)
        c["verification"]["alignement_verifie"]="false"
        with self.assertRaises(ValueError):
            config(c)

    def test_reject_fractional_and_negative(self):
        for x in (-1,1.1,np.inf):
            with self.assertRaises(ValueError):
                decision(np.array([x]),np.array([2]),1.,.05,1)

    def test_no_degenerate_grid(self):
        with self.assertRaises(ValueError):
            decision(np.array([4]),np.array([3,5]),.4,.05,1)

    def test_saturated_under_low_dose(self):
        d,p=decision(np.array([0,1,1]),np.array([0,0,1]),.5,.05,3)
        self.assertTrue(np.all(d==0))
        self.assertEqual(p[0],1.)


if __name__=="__main__":
    for row in failure_modes():
        print(*row)
    unittest.main(verbosity=2)

