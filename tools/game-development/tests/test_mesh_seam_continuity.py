import copy,hashlib,json,math,struct,tempfile,unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from unittest.mock import patch
from mesh_seam_continuity import *
def panel(x0,x1,y0,y1,z=0):
 a=(x0,y0,z);b=(x1,y0,z);c=(x1,y1,z);d=(x0,y1,z)
 return [(a,b,c),(a,c,d)]
LOW=panel(0,1,0,2);UP=panel(0,1,2.068,2.2);CAP=panel(0,1,1.99,2.073)
def spec():
 return {'id':'seam','meshes':['wall'],'path':[[0,2.034,-.2],[1,2.034,-.2]],'normal':[0,1],'depth':[0,.4],'offsets_y':[-.05,0,.05],'samples':11}
def contract(r=None,h='0'*64):return {'schema':SCHEMA,'asset_sha256':h,'regions':[spec()if r is None else r]}
def run(ts,r=None):
 r=spec()if r is None else r;validate(contract(r));return run_region(r,{'wall':Tree([(bounds(q),q)for q in ts])},{'rays':0,'triangle_checks':0})
def glb(ts,transformed=False):
 coords=[v for t in ts for v in t];pos=b''.join(struct.pack('<3f',*v)for v in coords);ix=struct.pack('<'+'H'*len(coords),*range(len(coords)));binary=pos+ix;binary+=b'\0'*(-len(binary)%4)
 node={'mesh':0,'name':'wall'}
 if transformed:node['translation']=[0,0,1]
 d={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[node],'meshes':[{'name':'wall','primitives':[{'attributes':{'POSITION':0},'indices':1,'mode':4}]}],'accessors':[{'bufferView':0,'componentType':5126,'count':len(coords),'type':'VEC3'},{'bufferView':1,'componentType':5123,'count':len(coords),'type':'SCALAR'}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(pos)},{'buffer':0,'byteOffset':len(pos),'byteLength':len(ix)}],'buffers':[{'byteLength':len(pos)+len(ix)}]}
 j=json.dumps(d).encode();j+=b' '*(-len(j)%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary
class SeamTests(unittest.TestCase):
 def test_gap_and_overlap(self):
  a=run(LOW+UP);b=run(LOW+UP+CAP);self.assertEqual([x['hits']for x in a['offsets']],[11,0,11]);self.assertEqual([x['hits']for x in b['offsets']],[11,11,11]);self.assertEqual(a['offsets'][1]['longest_consecutive_miss_samples'],11);self.assertEqual(a['offsets'][1]['sampled_miss_run_span_m'],1)
 def test_vent_exclusion(self):
  r=spec();r['offsets_y']=[0];r['exclusions']=[{'t':[.4,.6],'offset_y':[0,0],'reason':'declared vent'}]
  # planned vent x~.35..65, no wall through those central 3 samples.
  a=run(panel(0,.35,1.99,2.08)+panel(.65,1,1.99,2.08),r);row=a['offsets'][0];self.assertEqual((row['hits'],row['misses'],row['excluded']),(8,0,3));self.assertEqual(row['hit_fraction'],1)
  r['exclusions']=[{'t':[0,1],'offset_y':[0,0],'reason':'whole opening'}];a=run(LOW,r);self.assertTrue(a['no_assessment']);self.assertIsNone(a['offsets'][0]['hit_fraction'])
 def test_exclusion_does_not_hide_unrelated_gap(self):
  r=spec();r['offsets_y']=[0];r['exclusions']=[{'t':[.4,.6],'offset_y':[0,0],'reason':'vent'}];a=run(LOW+UP,r)['offsets'][0];self.assertEqual((a['hits'],a['misses'],a['excluded']),(0,8,3));self.assertEqual(a['longest_consecutive_miss_samples'],4)
 def test_finite_segment_and_parallel(self):
  r=spec();r['offsets_y']=[0];self.assertEqual(run(panel(0,1,1.9,2.2,.3),r)['advisory_misses'],11)
  t=[((0,2.034,-.5),(1,2.034,-.5),(1,2.034,.5)),((0,2.034,-.5),(1,2.034,.5),(0,2.034,.5))]
  self.assertEqual(run(t,r)['advisory_misses'],11)
 def test_world_yaw(self):
  # transform around Y; path and direction explicitly transformed, no inference.
  a=.61;c,s=math.cos(a),math.sin(a);rot=lambda v:(c*v[0]-s*v[2]+3,v[1]+.5,s*v[0]+c*v[2]-2)
  r=spec();r['path']=[list(rot(v))for v in r['path']];r['normal']=[-s,c]
  # endpoints at exact seam may be floating jitter. Use interior path samples.
  r['path']=[list(rot((.02,2.034,-.2))),list(rot((.98,2.034,-.2)))]
  self.assertEqual([x['hits']for x in run([tuple(rot(v)for v in q)for q in LOW+UP],r)['offsets']],[11,0,11])
 def test_bad_contract(self):
  for change in (lambda r:r.update(normal=[.1,1]),lambda r:r.update(normal=[1,0]),lambda r:r.update(depth=[0,0]),lambda r:r.update(samples=True),lambda r:r.update(offsets_y=[0,0]),lambda r:r.update(path=[[0,0,0],[0,1,0]]),lambda r:r.update(path=[[0,0,0],[10**400,1,0]]),lambda r:r.update(exclusions=[{'t':[0,1],'offset_y':[0,0],'reason':''}])):
   r=spec();change(r)
   with self.assertRaises(ValueError):validate(contract(r))
 def test_actual_glb_and_hash(self):
  with tempfile.TemporaryDirectory()as q:
   p=Path(q)/'fixture.glb';data=glb(LOW+UP);p.write_bytes(data);h=hashlib.sha256(data).hexdigest();r=analyze(p,contract(h=h));self.assertEqual([x['hits']for x in r['regions'][0]['offsets']],[11,0,11]);self.assertEqual(r['asset_sha256'],h)
   with self.assertRaisesRegex(ValueError,'digest mismatch'):analyze(p,contract())
   data=glb(LOW+UP,True);p.write_bytes(data)
   with self.assertRaises(ValueError):analyze(p,contract(h=hashlib.sha256(data).hexdigest()))
 def test_work_budget(self):
  with patch('mesh_seam_continuity.MAX_CHECKS',0):
   with self.assertRaisesRegex(ValueError,'budget'):run(LOW+UP)
 def test_predecode_vertex_budget(self):
  class G:
   meshes={'wall':{'primitives':[{'attributes':{'POSITION':0},'indices':1}]}};document={'accessors':[{'count':MAX_POSITIONS+1,'type':'VEC3','componentType':5126},{'count':3}]}
  with self.assertRaisesRegex(ValueError,'geometry budget'):declared(G(),'wall')
 def test_duplicate_json_and_raw_hash(self):
  with tempfile.TemporaryDirectory()as q:
   p=Path(q)/'contract.json';p.write_text('{"schema":"x","schema":"y"}')
   with self.assertRaisesRegex(ValueError,'duplicate'):load_contract(p)
   raw=json.dumps(contract()).encode();p.write_bytes(raw);a,h=load_contract(p);self.assertEqual(h,hashlib.sha256(raw).hexdigest());self.assertEqual(a,contract())
if __name__=='__main__':unittest.main()
