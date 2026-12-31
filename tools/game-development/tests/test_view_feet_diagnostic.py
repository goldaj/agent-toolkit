"""Synthetic camera-foot ray and capsule probes, no renderer or game."""
import unittest
from pathlib import Path
import sys, tempfile, subprocess, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from test_mesh_intersections import fixture
from unittest.mock import patch
from view_feet_diagnostic import audit

def plane(y):return [((-2,y,-2),(2,y,-2),(2,y,2)),((-2,y,-2),(2,y,2),(-2,y,2))]
def wall(x,lo=.1,hi=1.5):return [((x,lo,-1),(x,hi,-1),(x,hi,1)),((x,lo,-1),(x,hi,1),(x,lo,1))]
def cfg(eyes):return {'schema':'view-feet-diagnostic/1','collision_meshes':['fixture'],'radius':.31,'height':1.79,'eye_height':1.67,'eye_support_tolerance':.23,'foot_ray_half':.128,'head_ray':.133,'max_downward':30.,'minimum_eye_normal_y':.75,'minimum_foot_normal_y':.661,'capsule_lift':.023,'grid_cell':.55,'views':[{'id':k,'eye':v} for k,v in eyes.items()]}
def run(tris,eyes):
    with patch('view_feet_diagnostic.decoded',return_value=tris):return audit(None,cfg(eyes))
class Tests(unittest.TestCase):
    def test_floor_and_upper(self):
        d=run(plane(0)+plane(3),{'ground':[0,1.67,0],'upper':[0,4.67,0]});self.assertEqual(d['warning_views'],[]);self.assertAlmostEqual(d['views']['upper']['foot_support']['height'],3)
    def test_low_macro(self):
        d=run(plane(0),{'low':[0,1.2,0]})['views']['low'];self.assertIn('eye_height_mismatch',d['warnings']);self.assertIn('foot_support_absent',d['warnings'])
    def test_volume_crossing(self):
        d=run(plane(0)+wall(.20),{'inside':[0,1.67,0],'clear':[-1,1.67,0]});self.assertEqual(d['warning_views'],['inside']);self.assertAlmostEqual(d['views']['inside']['capsule_crossing_witness']['distance'],.20)
    def test_head(self):
        d=run(plane(0)+plane(1.75),{'ceiling':[0,1.67,0]})['views']['ceiling'];self.assertIn('head_ray_obstructed',d['warnings']);self.assertIn('volume_surface_within_radius',d['warnings'])
    def test_local_missing(self):
        d=run(plane(0),{'outside':[4,1.67,0]})['views']['outside'];self.assertIn('eye_support_absent',d['warnings']);self.assertIn('foot_support_absent',d['warnings'])
    def test_no_elevated_bypass(self):
        c=cfg({'x':[0,1.5,0]});c['views'][0]['elevated']=True
        with patch('view_feet_diagnostic.decoded',return_value=plane(0)):self.assertRaises(ValueError,audit,None,c)
    def test_cli_embedded_glb(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'f.glb';p.write_bytes(fixture([('fixture',plane(0)+wall(.2))]));c=Path(d)/'config.json';c.write_text(json.dumps(cfg({'blocked':[0,1.67,0]})));script=Path(__file__).resolve().parents[1]/'scene-3d/view_feet_diagnostic.py';r=subprocess.run([sys.executable,str(script),str(p),str(c)],capture_output=True,check=True);data=json.loads(r.stdout);self.assertEqual(data['warning_views'],['blocked']);self.assertIn('asset_sha256',data);self.assertIn('contract_sha256',data)
if __name__=='__main__':unittest.main()
