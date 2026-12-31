"""Synthetic capsule distances, surface exclusions and route sampling."""
from pathlib import Path
from copy import deepcopy
import json,sys,subprocess,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from capsule_route import audit,GLB,segtri,pttri,SCHEMA
from test_mesh_intersections import fixture

def panel(x,y0,y1,z0,z1):
    a,b,c,d=(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)
    return [(a,b,c),(a,c,d)]

class CapsuleTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"room.glb"
        self.path.write_bytes(fixture([("obstacle",panel(.28,0,2,-1,1)),("floor",[((-4,0,-4),(-4,0,4),(4,0,-4))])]))
        self.cfg={"schema":SCHEMA,"collision_meshes":["obstacle","floor"],
                  "radius":.31,"height":1.79,"probe_radius":.34,"step":.05,
                  "grid_cell":.55,"support_tolerance":.025,
                  "stations":[{"id":"near","foot":[0,0,0]},{"id":"margin","foot":[-.04,0,0]},
                              {"id":"far","foot":[-.5,0,0]}],
                  "route":[[-.5,0,-2],[.5,0,2],[.5,1,2]]}
    def run_audit(self,cfg=None):
        return audit(GLB(self.path),cfg if cfg is not None else self.cfg)
    def test_radius_vs_margin_and_floor(self):
        a=self.run_audit()["station_results"]
        self.assertAlmostEqual(a["near"]["distance"],.28,6)
        self.assertEqual(a["near"]["measure"],"within_capsule_radius")
        self.assertAlmostEqual(a["margin"]["distance"],.32,6)
        self.assertEqual(a["margin"]["measure"],"at_radius_or_probe_margin")
        self.assertIsNone(a["far"]["distance"])
        self.assertGreater(a["near"]["ignored_support_candidates"],0)
    def test_path_and_height_transition(self):
        out=self.run_audit()
        self.assertEqual(out["edges"][0]["measure"],"within_capsule_radius")
        self.assertEqual(out["edges"][1]["measure"],"skipped_height_transition")
        self.assertEqual(len(out["route_vertices"]),3)
        self.assertEqual(out,self.run_audit())
    def test_ceiling_probe_not_truncated_at_height(self):
        self.path.write_bytes(fixture([("obstacle",[((-3,1.81,-3),(3,1.81,-3),(-3,1.81,3))]),("floor",[((-4,0,-4),(-4,0,4),(4,0,-4))])]))
        a=self.run_audit()["station_results"]["near"]
        self.assertAlmostEqual(a["distance"],.33,6)
        self.assertEqual(a["measure"],"at_radius_or_probe_margin")
    def test_segment_triangle_contact_edge_and_degeneracy(self):
        t=((0,0,0),(1,0,0),(0,1,0))
        self.assertAlmostEqual(segtri((.1,.1,-1),(.1,.1,1),*t),0)
        self.assertAlmostEqual(segtri((.1,.1,1),(.1,.1,2),*t),1)
        self.assertAlmostEqual(segtri((.5,.5,0),(.5,.5,0),*t),0)
        self.assertAlmostEqual(pttri((0,1,0),(0,0,0),(0,0,0),(1,0,0)),1)
        self.assertAlmostEqual(segtri((.5,1,0),(.5,2,0),(0,0,0),(1,0,0),(1,0,0)),1)
    def test_invalid_budget_contract(self):
        for key,v in [("radius",True),("height",.1),("probe_radius",.1),("step",.00001),("grid_cell",.00001),("support_tolerance",.5),("collision_meshes",["missing"])]:
            c=deepcopy(self.cfg);c[key]=v
            with self.subTest(key=key):
                with self.assertRaises(ValueError):self.run_audit(c)
        c=deepcopy(self.cfg);c["stations"][0]["foot"]=[0,float("nan"),0]
        with self.assertRaises(ValueError):self.run_audit(c)
    def test_cli_hashes_and_diagnostic_only(self):
        q=self.path.with_suffix(".json");q.write_text(json.dumps(self.cfg),encoding="utf8")
        tool=Path(__file__).resolve().parents[1]/"scene-3d"/"capsule_route.py"
        run=subprocess.run([sys.executable,str(tool),str(self.path),str(q)],capture_output=True)
        self.assertEqual(run.returncode,0,run.stderr)
        out=json.loads(run.stdout);self.assertEqual(len(out["asset_sha256"]),64)
        self.assertEqual(len(out["contract_sha256"]),64);self.assertNotIn("ok",out)
        q.write_text("{}",encoding="utf8")
        self.assertEqual(subprocess.run([sys.executable,str(tool),str(self.path),str(q)],capture_output=True).returncode,2)

if __name__=="__main__":unittest.main()
