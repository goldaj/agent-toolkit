import unittest,sys,tempfile,subprocess,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from test_mesh_intersections import fixture
import coplanar_axis_probe as module
from coplanar_axis_probe import probe
class Test(unittest.TestCase):
 def test_overlap_touch(self):
  a=((0,0,0),(1,0,0),(0,1,0));b=((.25,.25,0),(.75,.25,0),(.25,.75,0));c=((1,0,0),(2,0,0),(1,1,0));q=probe([a,b,c]);self.assertEqual(q['warning_count'],1);self.assertAlmostEqual(q['warnings'][0]['area_m2'],.125);self.assertTrue(q['warnings'][0]['same_facing'])
 def test_offset_and_opposite(self):
  a=((0,0,0),(1,0,0),(0,1,0));b=tuple((x,y,.001) for x,y,z in a);self.assertEqual(probe([a,b])['warning_count'],0);self.assertFalse(probe([a,tuple(reversed(a))])['warnings'][0]['same_facing'])
 def test_budget(self):
  a=((0,0,0),(1,0,0),(0,1,0));
  with self.assertRaises(ValueError):probe([a,a,a],max_pairs=1)
  with self.assertRaises(ValueError):probe([a,a,a],max_plane_pairs=1)
 def test_axis_rigid_transforms(self):
  a=((0,0,0),(1,0,0),(0,1,0));b=((.25,.25,0),(.75,.25,0),(.25,.75,0));
  for f in (lambda x,y,z:(x+3.46,y-.78,z+.17),lambda x,y,z:(z,y,-x)):
   q=probe([[f(*p) for p in t] for t in (a,b)]);self.assertEqual(q['warning_count'],1);self.assertAlmostEqual(q['warnings'][0]['area_m2'],.125)
  # General rotation deliberately OUT OF SCOPE: all three axis spreads nonzero.
  q=probe([[((x-z)/2,(x+y+z)/3,(y-z)/2) for x,y,z in t] for t in (a,b)]);self.assertEqual(q['axis_triangles'],0)
 def test_cli_synthetic_and_refusal(self):
  a=((0.,0.,0.),(1.,0.,0.),(0.,1.,0.));b=((.25,.25,0.),(.75,.25,0.),(.25,.75,0.))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'scene.glb';q=Path(d)/'result.json';p.write_bytes(fixture([('target',[a,b])]))
   argv=[sys.executable,'-B',module.__file__,str(p),'--mesh','target','--out',str(q)]
   rr=subprocess.run(argv,capture_output=True,text=True);self.assertEqual(rr.returncode,0,rr.stderr)
   out=json.loads(q.read_text());self.assertEqual(out['glb_sha256'],hashlib.sha256(p.read_bytes()).hexdigest());self.assertEqual(out['meshes']['target']['warning_count'],1)
   witnessed=q.read_bytes();self.assertNotEqual(subprocess.run(argv,capture_output=True).returncode,0);self.assertEqual(q.read_bytes(),witnessed)
   self.assertNotEqual(subprocess.run(argv+['--mesh','target'],capture_output=True).returncode,0)
   self.assertNotEqual(subprocess.run([sys.executable,'-B',module.__file__,str(p),'--mesh','unknown','--out',str(Path(d)/'unknown.json')],capture_output=True).returncode,0)
 def test_invalid_finite_and_budget(self):
  a=((0.,0.,0.),(1.,0.,0.),(0.,1.,0.))
  for kw in ({'plane_eps':float('nan')},{'min_area':float('inf')},{'max_pairs':True},{'max_plane_pairs':0}):
   with self.assertRaises(ValueError):probe([a],**kw)
  with self.assertRaises(ValueError):probe([((0,0,float('nan')),(1,0,0),(0,1,0))])
if __name__=='__main__':unittest.main()
