"""Tests unitaires sur nombres et cartes SYNTHÉTIQUES."""
import unittest
from edx import np, ROOT, SYN, config, lire, chemin
from calculs import bloc, filtre, phase, intersection, prepare, division, rapport, stats

D=ROOT/(SYN+"_banc")
def exemple(s):
    return D/(SYN+"_"+s)


class Calculs(unittest.TestCase):
    def test_phase(self):
        a=np.random.default_rng(42).normal(size=(64,80))
        self.assertEqual(phase(a,np.roll(a,(3,-4),(0,1)))["dy_dx"],[-3,4])
        self.assertIsNone(phase(a,np.ones_like(a)))

    def test_recadrage(self):
        a=np.arange(100).reshape(10,10)
        b=np.roll(a,(1,-2),(0,1))
        f,s=intersection(a.shape,{"a":[0,0],"b":[-1,2]})
        np.testing.assert_array_equal(a[f],b[s["b"]])
        self.assertEqual(a[f].shape,(9,8))
        with self.assertRaises(ValueError):
            intersection(a.shape,{"a":[10,0]})

    def test_bloc(self):
        np.testing.assert_equal(bloc(np.arange(15).reshape(3,5),2),[[12,20]])
        with self.assertRaises(ValueError):
            bloc(np.ones((2,2)),3)

    def test_filtre(self):
        a=np.full((15,15),20.)
        z,v=filtre(a,a,1)
        np.testing.assert_allclose(z,a)
        for i in [0,7]:
            k=np.exp(-np.arange(-min(i,4),5)**2/2)
            self.assertAlmostEqual(v[i,i],20*((k*k).sum()/k.sum()**2)**2)

    def test_fond(self):
        a=np.full((4,4),10.)
        x,v=prepare(a,"B",2,0,a,.5)
        np.testing.assert_allclose(x,20)
        np.testing.assert_allclose(v,50)
        self.assertIsNone(prepare(a,"A",2,0)[1])
        with self.assertRaises(ValueError):
            prepare(a,"A",1,0,a,1)

    def test_division(self):
        np.testing.assert_equal(division(np.array([1.,0.,4.]),np.array([0.,2.,2.])),[np.nan,0,2])

    def test_masque(self):
        x=np.array([0.,2.,10.,20.,100.,-1])
        y=np.array([0.,50.,10.,100.,20.,80.])
        out=rapport((x,np.abs(x)),(y,y),10,.35)
        np.testing.assert_equal(out["valide"],[False,False,False,True,True,False])
        self.assertEqual(out["code"][2],16)
        self.assertAlmostEqual(out["u"][3],.2*np.sqrt(1/20+1/100))
        self.assertTrue(np.isnan(out["ratio"][-1]))

    def test_stats(self):
        x=np.array([0.,1.,2.,3.])
        out=rapport((x,None),(np.array([1.,0.,1.,1.]),None),10,.35)
        s=stats(out,x<2,2)
        self.assertEqual(s["mediane_matrice"],0.)
        self.assertEqual(s["fraction_parmi_valides"],1/3)
        self.assertIsNone(stats(out,None,None)["mediane_matrice"])
        empty=rapport((x,None),(x*0,None),10,.35)
        self.assertIsNone(stats(empty,None,1)["fraction_parmi_valides"])

    def test_biais_selection(self):
        x=np.array([1.,2.,30.])
        y=np.full(3,100.)
        out=rapport((x,x),(y,y),10,.35)
        s=stats(out,x>0,.1)
        self.assertAlmostEqual(s["couverture_matrice"],1/3)
        self.assertAlmostEqual(s["mediane_matrice_avant_masque"],.02)
        self.assertAlmostEqual(s["mediane_matrice"],.30)

    def test_propagation_fond(self):
        a=np.full((2,2),100.)
        x=prepare(a,"B",1,0,a*.4,.5)
        out=rapport(x,(a,a),10,.35)
        np.testing.assert_allclose(out["u"],np.sqrt(110+.8**2*100)/100)
        np.testing.assert_allclose(out["n_eff_x"],80**2/110)

    def test_invariance(self):
        g=np.random.default_rng(17).uniform(.2,1.3,(40,40))
        for b,s in [(1,0),(2,1.2),(4,2)]:
            out=rapport(prepare(g*200,"B",b,s),prepare(g*500,"B",b,s),10,.35)
            np.testing.assert_allclose(out["ratio_masque"],.4)

    def test_config(self):
        c=config(dict(niveau="B",cartes={"A":{"fichier":"a"},"B":{"fichier":"b"}},rapports=[dict(x="A",y="B")]))
        self.assertEqual(c["bloc"],1)
        for k,v in [("bloc",0),("sigma",-1),("pixel_um",0),("inconnu",1)]:
            with self.assertRaises(ValueError):
                config({**c,k:v})

    def test_chemin(self):
        with self.assertRaises(ValueError):
            chemin("../interdit")

    def test_formats(self):
        self.assertEqual(lire(exemple("Fe.csv"),"B").shape,(96,128))
        self.assertEqual(lire(exemple("Si.tif"),"B").shape,(96,128))
        self.assertTrue(lire(exemple("Fe.png"),"A","R").max()>0)
        self.assertEqual(lire(exemple("Fe.png"),"A","B").max(),0)
        self.assertTrue(lire(exemple("matrice.png"),"ROI").any())
        with self.assertRaises(ValueError):
            lire(exemple("Fe.png"),"B")
        with self.assertRaises(ValueError):
            lire(exemple("Fe.png"),"A")


if __name__=="__main__":
    unittest.main(verbosity=2)

