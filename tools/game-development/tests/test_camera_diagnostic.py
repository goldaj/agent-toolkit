"""Synthetic geometric camera tests independent of all game data."""
from copy import deepcopy
from pathlib import Path
import math
import subprocess
import json
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from camera_diagnostic import audit,GLB,local_ray,ray_triangle,ray_box
from test_mesh_intersections import fixture


def panel(z,r):
    a,b,c,d=(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)
    return [(a,b,c),(a,c,d)]


class CameraDiagnosticTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"fixture.glb"
        self.path.write_bytes(fixture([("wall",panel(-2,10)),("prop",panel(-1,.22))]))
        self.cfg={"schema":"camera-diagnostic/1","grid":[9,5],
                  "objects":[{"id":"w","mesh":"wall","role":"architecture"},{"id":"p","mesh":"prop","role":"prop"}],
                  "views":[{"id":"front","eye":[0,0,0],"target":[0,0,-1],"fov_vertical_deg":60,"aspect":1.8,"focus_ids":["p"]}]}

    def run_audit(self,cfg=None):
        return audit(GLB(self.path),cfg or self.cfg)["views"]["front"]

    def test_occlusion_and_center(self):
        r=self.run_audit()
        self.assertEqual(r["center"]["object_id"],"p")
        self.assertAlmostEqual(r["center"]["distance"],1)
        self.assertGreater(r["roles"]["architecture"]["fraction"],.5)
        self.assertGreater(r["focus_fraction"],0)
        self.assertEqual(r["hit_fraction"],1)
        self.assertEqual(r["near_fraction"],0)
        self.assertEqual(r,self.run_audit())

    def test_prop_hidden_after_wall(self):
        self.cfg["objects"][1]["translation"]=[0,0,-2]
        r=self.run_audit()
        self.assertEqual(r["center"]["object_id"],"w")
        self.assertEqual(r["focus_fraction"],0)
        self.assertEqual(r["dominant_object_fraction"],1)

    def test_near_surface_warning_metric_and_rotation(self):
        self.cfg["objects"][1]["translation"]=[0,0,.7]
        r=self.run_audit()
        self.assertGreater(r["near_fraction"],0)
        self.assertAlmostEqual(r["center"]["distance"],.3)
        p,d=local_ray((2,0,0),(1,0,0),(1,0,0),math.pi/2)
        self.assertAlmostEqual(p[2],1)
        self.assertAlmostEqual(d[2],1)

    def test_no_hits(self):
        self.cfg["views"][0]["target"]=[0,0,1]
        r=self.run_audit()
        self.assertIsNone(r["center"])
        self.assertIsNone(r["distance_median"])
        self.assertEqual(r["hit_fraction"],0)

    def test_strict_scope_and_camera_input(self):
        c=deepcopy(self.cfg);c["objects"].pop()
        with self.assertRaises(ValueError):self.run_audit(c)
        c["excluded_meshes"]=[{"mesh":"prop","reason":"Explicit example exclusion"}]
        c["views"][0]["focus_ids"]=[]
        self.assertEqual(self.run_audit(c)["dominant_object_fraction"],1)
        c=deepcopy(self.cfg);c["views"][0]["target"]=[0,0,0]
        with self.assertRaises(ValueError):self.run_audit(c)
        c=deepcopy(self.cfg);c["grid"]=[8,5]
        with self.assertRaises(ValueError):self.run_audit(c)

    def test_declared_facing(self):
        self.cfg["objects"][1]["front"]={"point":[0,0,-1],"normal":[0,0,1]}
        self.assertAlmostEqual(self.run_audit()["declared_focus_facing_cosine"]["p"],1)
        self.cfg["objects"][1]["front"]["normal"]=[0,0,-1]
        self.assertAlmostEqual(self.run_audit()["declared_focus_facing_cosine"]["p"],-1)

    def test_cli_status_hashes_and_no_art_gate(self):
        path=self.path.with_suffix(".json")
        path.write_text(json.dumps(self.cfg),encoding="utf8")
        tool=Path(__file__).resolve().parents[1]/"scene-3d"/"camera_diagnostic.py"
        proc=subprocess.run([sys.executable,str(tool),str(self.path),str(path)],capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        result=json.loads(proc.stdout)
        self.assertEqual(len(result["asset_sha256"]),64)
        self.assertEqual(len(result["contract_sha256"]),64)
        self.assertNotIn("ok",result)
        path.write_text("{}",encoding="utf8")
        proc=subprocess.run([sys.executable,str(tool),str(self.path),str(path)],capture_output=True)
        self.assertEqual(proc.returncode,2)
        self.assertIn("error",json.loads(proc.stdout))

    def test_ray_boundaries(self):
        self.assertAlmostEqual(ray_box((0,0,0),(0,0,-1),((-1,-1,-2),(1,1,-1)),.05,10),1)
        self.assertIsNone(ray_box((2,0,0),(0,0,-1),((-1,-1,-2),(1,1,-1)),.05,10))
        self.assertAlmostEqual(ray_triangle((0,0,0),(0,0,-1),panel(-2,1)[0],.05,10),2)


if __name__=="__main__":
    unittest.main()
