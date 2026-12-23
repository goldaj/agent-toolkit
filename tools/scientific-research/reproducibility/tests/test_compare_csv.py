from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from compare_csv import compare_csv

class CsvTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a=Path(self.tmp.name)/"a.csv"; self.b=Path(self.tmp.name)/"b.csv"
        self.a.write_text("scenario,value\na,1.00\nb,2.0\n")
    def check(self, data, **kw):
        self.b.write_text(data)
        compare_csv(self.a,self.b,{"value"},**kw)
    def test_numeric_eq_and_tolerance(self):
        self.check("scenario,value\na,1.00000000001\nb,2\n")
        self.check("scenario,value\na,1.02\nb,2\n",rel_tol=.03)
    def test_difference_and_nonfinite(self):
        for v in ("1.02","nan","inf"):
            with self.assertRaises(ValueError): self.check("scenario,value\na,"+v+"\nb,2\n")
    def test_row_and_header_mismatch(self):
        for value in ("scenario,value\na,1\n","value,scenario\n1,a\n2,b\n","scenario,scenario\na,1\nb,2\n","scenario,value\nb,2\na,1\n","scenario,value\na\nb,2\n"):
            with self.assertRaises(ValueError): self.check(value)
    def test_invalid_tolerance(self):
        with self.assertRaises(ValueError): self.check("scenario,value\na,1\nb,2\n",abs_tol=-1)

if __name__=="__main__": unittest.main()
