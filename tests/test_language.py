"""Both languages: every text has a translation, with the same blanks to fill in."""
import ast
import re
import unittest
from edx import ROOT, config, np
from audit import avis, page
from calculs import stats, rapport
from langue import COLUMNS, EN, choisir

CODE=["edx.py","audit.py","calculs.py","simulations/simulate.py","simulations/check_outputs.py"]


def texts():
    for name in CODE:
        for node in ast.walk(ast.parse((ROOT/name).read_text(encoding="utf-8"))):
            if isinstance(node,ast.Call) and getattr(node.func,"id","")=="tr":
                arg=node.args[0]
                for part in [arg.body,arg.orelse] if isinstance(arg,ast.IfExp) else [arg]:
                    if isinstance(part,ast.Constant):
                        yield part.value


class Language(unittest.TestCase):
    def tearDown(self):
        choisir("en")

    def test_everything_translated(self):
        found=set(texts())
        self.assertGreater(len(found),60)
        self.assertEqual(found-set(EN),set())

    def test_same_blanks(self):
        for fr,en in EN.items():
            self.assertEqual(re.findall("{.*?}",fr),re.findall("{.*?}",en),fr)

    def test_columns(self):
        one=np.ones((2,2))
        self.assertEqual(set(stats(rapport((one,None),(one,None),10,.35),one>0,.1))-set(COLUMNS),set())
        self.assertEqual(len(set(COLUMNS.values())),len(COLUMNS))

    def test_switch(self):
        rules=dict(alpha=.05)
        self.assertEqual(avis(0,.5,.9),"No valid area")
        self.assertIn("5.00 %",page([],[],False,rules))
        choisir("fr")
        self.assertEqual(avis(0,.5,.9),"Aucune zone valide")
        self.assertIn("5,00 %",page([],[],False,rules))
        with self.assertRaisesRegex(ValueError,"Champs autorisés"):
            config({"inconnu":1})


if __name__=="__main__":
    unittest.main(verbosity=2)
