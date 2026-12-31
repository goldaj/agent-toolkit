"""Synthetic support-gap tests; no project assets or game claims."""
import unittest
from pathlib import Path
import sys, tempfile, subprocess, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from test_mesh_intersections import fixture
from mesh_support_gap import audit_mesh,projected_height

def box(x,y,z,w,h,d):
    p=[(x,y,z),(x+w,y,z),(x+w,y,z+d),(x,y,z+d),(x,y+h,z),(x+w,y+h,z),(x+w,y+h,z+d),(x,y+h,z+d)]
    return [tuple(p[i] for i in t) for t in ((0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0))]

class Tests(unittest.TestCase):
    def test_ray(self):
        self.assertAlmostEqual(projected_height([(0,0,0),(1,1,0),(0,1,1)],.25,.25),.5)
        self.assertIsNone(projected_height([(0,0,0),(1,1,0),(0,1,1)],.8,.8))
        self.assertIsNone(projected_height([(0,0,0),(0,1,0),(0,1,1)],0,.5))
    def test_float(self):
        r=audit_mesh(box(0,0,0,1,.1,1)+box(.2,.124,.2,.3,.2,.3));v=r['near_gap_warnings'];self.assertEqual(len(v),1);self.assertAlmostEqual(v[0]['minimum_gap'],.024);self.assertEqual(v[0]['coverage'],1)
    def test_contact_and_joint(self):
        for y in (.1,.102,.099):
            with self.subTest(y=y):self.assertFalse(audit_mesh(box(0,0,0,1,.1,1)+box(.2,y,.2,.3,.2,.3))['near_gap_warnings'])
    def test_far_suspended_or_no_surface(self):
        self.assertFalse(audit_mesh(box(0,0,0,1,.1,1)+box(.2,.5,.2,.3,.2,.3))['near_gap_warnings']);self.assertFalse(audit_mesh(box(0,0,0,1,.1,1)+box(1.2,.124,.2,.3,.2,.3))['near_gap_warnings'])
    def test_false_bbox(self):
        # Projection overlaps AABB, but triangle's true projected area does not.
        t=[((0,.1,0),(1,.1,0),(0,.1,1))]
        self.assertFalse(audit_mesh(t+box(.8,.124,.8,.1,.2,.1))['near_gap_warnings'])
    def test_threshold(self):
        self.assertRaises(ValueError,audit_mesh,box(0,0,0,1,1,1),min_gap=.08,max_gap=.02)
    def test_cli_embedded_glb(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'f.glb';p.write_bytes(fixture([('fixture',box(0,0,0,1,.1,1)+box(.2,.124,.2,.3,.2,.3))]));script=Path(__file__).resolve().parents[1]/'scene-3d/mesh_support_gap.py';out=Path(d)/'report.json';r=subprocess.run([sys.executable,str(script),str(p),'--mesh','fixture','--out',str(out)],capture_output=True,check=True);data=json.loads(out.read_bytes());self.assertEqual(data,json.loads(r.stdout));self.assertEqual(len(data['meshes']['fixture']['near_gap_warnings']),1)
            with self.assertRaises(subprocess.CalledProcessError):subprocess.run([sys.executable,str(script),str(p),'--mesh','fixture','--out',str(out)],capture_output=True,check=True)
            p.write_bytes(fixture([('reference',box(0,0,0,1,.1,1)),('fixture',box(0,0,0,1,.1,1))],translated=True));r=subprocess.run([sys.executable,str(script),str(p),'--mesh','fixture'],capture_output=True);self.assertEqual(r.returncode,2)
if __name__=='__main__':unittest.main()
