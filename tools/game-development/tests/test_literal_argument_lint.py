from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"source-qa"))
from literal_argument_lint import inspect


class LiteralArgumentLintTests(unittest.TestCase):
    def test_literal_position_and_keyword(self):
        src="obj.beam(a,b,c,d,e,9)\nbeam(a,b,c,d,width=2)\nobj.beam(a,b,c,d,e,.3)"
        self.assertEqual([x["value"] for x in inspect(src,"beam",6,"width",2)],[9,2])

    def test_no_evaluation_or_star_guess(self):
        src="obj.beam(a,b,c,d,e,1+3)\nobj.beam(*args,9)\nobj.other(a,b,c,d,e,10)\nobj.beam(a,b,c,d,e,-6)"
        self.assertEqual([x["value"] for x in inspect(src,"beam",6,"width",2)],[-6])

    def test_bad_position(self):
        with self.assertRaises(ValueError):inspect("beam()", "beam", 0, "width", 2)
