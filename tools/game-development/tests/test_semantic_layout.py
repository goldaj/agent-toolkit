import copy
import importlib.util
import pathlib
import unittest

SCRIPT=pathlib.Path(__file__).resolve().parents[1]/"scene-3d"/"semantic_layout.py"
spec=importlib.util.spec_from_file_location("semantic_layout",SCRIPT)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def fixture():
    return {"schema":"semantic-layout/1","room":[0,0,12,8],
            "reserved":[[5,0,7,5]],"zones":{"west":[0,0,4,8],"east":[8,0,12,8],"north":[4,5,8,8]},
            "clearance":.15,"grid_step":.4,"wall_max_distance":.6,
            "modules":[
                {"id":"stock","role":"storage","zone":"west","wall":True,"variants":[
                    {"mesh":"rack-A","footprint":[2.8,.8]},{"mesh":"rack-B","footprint":[2.4,.9]}]},
                {"id":"work","role":"production","zone":"east","variants":[
                    {"mesh":"bench-A","footprint":[2,1.3]},{"mesh":"bench-B","footprint":[2.8,1]}]},
                {"id":"show","role":"display","zone":"north","variants":[
                    {"mesh":"case-A","footprint":[2.1,1.0]},{"mesh":"case-B","footprint":[1.6,1.2]}]}
            ]}


class LayoutTests(unittest.TestCase):
    def test_variation_and_constraints(self):
        c=fixture();runs=[m.propose(c,s) for s in range(10)]
        self.assertEqual(runs[0],m.propose(c,0))
        self.assertGreaterEqual(len({r["signature"] for r in runs}),5)
        self.assertGreaterEqual(len({tuple(p["mesh"] for p in r["placements"]) for r in runs}),3)
        for r in runs:
            ps=r["placements"]
            for i,p in enumerate(ps):
                b=p["bounds"]
                self.assertTrue(m.contained(b,c["room"],c["clearance"]))
                self.assertTrue(m.contained(b,c["zones"][p["zone"]]))
                self.assertFalse(any(m.intersects(b,o,c["clearance"]) for o in c["reserved"]))
                self.assertFalse(any(m.intersects(b,q["bounds"],c["clearance"]) for q in ps[:i]))
            stock=next(p for p in ps if p["id"]=="stock")
            a,b,u,v=stock["bounds"];ds=[8-v,a,b,12-u];nearest=min(ds)
            self.assertLessEqual(nearest,c["wall_max_distance"])
            self.assertTrue(any(abs(x-nearest)<1e-8 and stock["quarter_turn"]==[2,3,0,1][i] for i,x in enumerate(ds)))

    def test_wall_anchor_rejects_center(self):
        c=fixture();c["zones"]["west"]=[2,2,4.9,6]
        with self.assertRaises(ValueError):m.propose(c,0)

    def test_reject_infeasible(self):
        c=fixture();c["reserved"]=[c["room"]]
        with self.assertRaises(ValueError):m.propose(c,0)

    def test_invalid_variants(self):
        for bad in ([0,0],[False],[1.0],[],[4]):
            c=fixture();c["modules"][0]["variants"][0]["orientations"]=bad
            with self.assertRaises(ValueError):m.propose(c,0)
        c=fixture();c["modules"][0]["variants"][0]["footprint"]=[True,1]
        with self.assertRaises(ValueError):m.propose(c,0)
        c=fixture();c["modules"][0]["variants"][1]["mesh"]="rack-A"
        with self.assertRaises(ValueError):m.propose(c,0)

    def test_geometry_witnesses(self):
        c=fixture();v=c["modules"][0]["variants"]
        v[0]["geometry_sha256"]="a"*64
        with self.assertRaises(ValueError):m.propose(c,0)
        v[1]["geometry_sha256"]="a"*64
        with self.assertRaises(ValueError):m.propose(c,0)
        v[1]["geometry_sha256"]="b"*64
        self.assertIn(next(p for p in m.propose(c,0)["placements"] if p["id"]=="stock")["geometry_sha256"],("a"*64,"b"*64))

    def test_candidate_budget_counts_rotations(self):
        c=fixture();c["grid_step"]=.08
        with self.assertRaisesRegex(ValueError,"budget"):m.propose(c,0)

if __name__=="__main__":unittest.main()
