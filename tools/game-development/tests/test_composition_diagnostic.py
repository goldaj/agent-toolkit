import copy
import importlib.util
import pathlib
import unittest

SCRIPT=pathlib.Path(__file__).resolve().parents[1]/"scene-3d"/"composition_diagnostic.py"
spec=importlib.util.spec_from_file_location("composition_diagnostic",SCRIPT)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    return {"schema":"composition-diagnostic/1","grid_step":1,"far_distance":2,
        "wall_near":.25,"warn_far_fraction":.4,"warn_wall_run":3,
        "levels":[{"id":"lower","rooms":[{"id":"room","bounds":[[0,0,10,4]]}],
            "walls":[{"id":"south","segment":[0,0,10,0]}],
            "objects":[{"role":"furniture","bounds":[0,0,2,2]},
                       {"role":"opening","bounds":[4,-.1,5,.1]}]}]}


class CompositionDiagnostic(unittest.TestCase):
    def test_sparse_vs_decorated(self):
        c=fixture()
        a=module.inspect(c)
        r=a["levels"][0]["rooms"][0];w=a["levels"][0]["walls"][0]
        self.assertEqual(r["samples"],40)
        self.assertEqual(r["occupied_fraction"],.1)
        self.assertGreater(r["far_fraction"],.4)
        self.assertEqual(w["coverage_fraction"],.3)
        self.assertEqual(w["longest_uncovered_run"],5)
        self.assertEqual(len(a["warnings"]),2)
        c["levels"][0]["objects"] += [{"role":"furniture","bounds":[5,0,7,2]},
            {"role":"furniture","bounds":[8,1,10,3]},
            {"role":"wall-decor","bounds":[7,0,9,.1]}]
        b=module.inspect(c)
        self.assertLess(b["levels"][0]["rooms"][0]["far_fraction"],r["far_fraction"])
        self.assertEqual(b["levels"][0]["walls"][0]["longest_uncovered_run"],2)
        self.assertEqual(b["warnings"],[])

    def test_levels_dedup_and_explicit_exclusion(self):
        c=fixture()
        room=c["levels"][0]["rooms"][0]
        room["bounds"].append([0,0,10,4]);room["exclude"]=[[0,0,2,2]]
        c["levels"].append({"id":"upper","rooms":[{"id":"room","bounds":[[0,0,10,4]]}],"objects":[]})
        r=module.inspect(c)
        self.assertEqual(r["levels"][0]["rooms"][0]["samples"],36)
        self.assertEqual(r["levels"][0]["rooms"][0]["occupied_fraction"],0)
        self.assertEqual(r["levels"][1]["rooms"][0]["far_fraction"],1)
        self.assertIsNone(r["levels"][1]["rooms"][0]["max_distance"])

    def test_wall_projection_union_and_distant_objects(self):
        c=fixture()
        c["levels"][0]["objects"] += [{"role":"wall-decor","bounds":[1,0,3,.1]},
            {"role":"wall-decor","bounds":[8,2,10,3]}]
        w=module.inspect(c)["levels"][0]["walls"][0]
        self.assertEqual(w["coverage_fraction"],.4)
        self.assertEqual(w["wall_decor_fraction"],.2)
        self.assertEqual(w["opening_fraction"],.1)
        self.assertEqual(w["longest_uncovered_run"],5)

    def test_invalid_inputs(self):
        for key,val in (("grid_step",0),("far_distance",float("nan")),("warn_far_fraction",2),("max_grid_samples",1)):
            c=fixture();c[key]=val
            with self.assertRaises(ValueError): module.inspect(c)
        c=fixture();c["levels"][0]["walls"][0]["segment"]=[0,0,1,1]
        with self.assertRaises(ValueError): module.inspect(c)
        c=fixture();c["levels"].append(copy.deepcopy(c["levels"][0]))
        with self.assertRaises(ValueError): module.inspect(c)

if __name__=="__main__":unittest.main()
