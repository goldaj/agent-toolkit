import math,unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scene-3d"))
from spike_fans import suspicious_fans,audit
from test_mesh_intersections import fixture
import tempfile,subprocess,json,random
def cone(h,r,n=8):
    ring=[(r*math.cos(j*2*math.pi/n),0,r*math.sin(j*2*math.pi/n)) for j in range(n)]
    return [((0,h,0),ring[i],ring[(i+1)%n]) for i in range(n)]
class Tests(unittest.TestCase):
 def test_fault(self):self.assertEqual(len(suspicious_fans(cone(.84,.018))),1)
 def test_normal(self):self.assertEqual(suspicious_fans(cone(.04,.018)),[])
 def test_short(self):self.assertEqual(suspicious_fans(cone(.10,.003)),[])
 def test_flat(self):self.assertEqual(suspicious_fans(cone(0,.3)),[])
 def test_rod(self):
    a=cone(.02,.03);ring=[(r[1][0],0,r[1][2]) for r in a]
    upper=[(x,1,z) for x,_,z in ring]
    rod=[]
    for i in range(len(ring)):
      j=(i+1)%len(ring);rod.extend([(ring[i],ring[j],upper[j]),(ring[i],upper[j],upper[i]),((0,1,0),upper[i],upper[j]),((0,0,0),ring[i],ring[j])])
    self.assertFalse(suspicious_fans(rod))
 def test_disconnected(self):self.assertFalse(suspicious_fans([((0,.84,0),(.01,0,0),(-.01,0,0))]))
 def test_determinism_duplicate_and_weld(self):
    triangles=cone(.84,.018);base=suspicious_fans(triangles);random.Random(17).shuffle(triangles)
    self.assertEqual(suspicious_fans(triangles+triangles),base)
    self.assertEqual(suspicious_fans([tuple(reversed(t)) for t in triangles]),base)
 def test_parameters_and_malformed(self):
    for kw in ({'weld':0},{'min_faces':True},{'diameter_ratio':1.0},{'max_axial_ratio':1.1},{'min_length':float('nan')}):
      with self.assertRaises(ValueError):suspicious_fans(cone(.84,.018),**kw)
    with self.assertRaises(ValueError):suspicious_fans([((0,0,0),(0,1,1),(3,2,float('inf')))])
 def test_glb_scoping(self):
    with tempfile.TemporaryDirectory() as td:
      p=pathlib.Path(td)/'mesh.glb';p.write_bytes(fixture([('long',cone(.84,.018)),('normal',cone(.04,.018))]))
      r=audit(p);self.assertEqual(r['count'],1);self.assertEqual(r['meshes'],['long','normal']);self.assertEqual(audit(p,['normal'])['count'],0)
      for bad in ([],['missing'],['long','long']):
        with self.assertRaises(ValueError):audit(p,bad)
      p.write_bytes(fixture([('long',cone(.84,.018)),('normal',cone(.04,.018))],translated=True))
      with self.assertRaises(ValueError):audit(p,['normal'])
      self.assertEqual(audit(p,['long'])['count'],1)
      cmd=[sys.executable,str(pathlib.Path(__file__).resolve().parents[1]/'scene-3d/spike_fans.py'),str(p),'--mesh','long']
      proc=subprocess.run(cmd,capture_output=True,check=True);self.assertEqual(json.loads(proc.stdout)['count'],1)
if __name__=='__main__':unittest.main()
