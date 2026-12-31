import copy,math,unittest,json,tempfile,struct,hashlib
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from mesh_region_topography_pinned import probe,compare,validate,analyze,declared_triangles,declared_positions,load_contract,canonical_hash,SCHEMA
B=[[0,0,0],[1,1,1]];G=[32,32]
def mesh(f,n=12,omit=lambda i,j:False):
 a=[]
 for i in range(n):
  for j in range(n):
   if omit(i,j):continue
   pts=[(x,f(x,z),z) for x,z in [(i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n)]];a.extend([(pts[0],pts[1],pts[2]),(pts[0],pts[2],pts[3])])
 return a
def run(t,b=B,g=G):return probe(t,b,g,{'triangle_scans':0,'probe_checks':0})
def reg(n,b=B,g=G):return dict(id=n,mesh=n,bounds=b,grid=g)
class Topography(unittest.TestCase):
 def test_plane_and_sampling_density(self):
  a=run(mesh(lambda x,z:.3,4));b=run(mesh(lambda x,z:.3,19));self.assertEqual(a['hit_fraction'],1);self.assertEqual(b['hit_fraction'],1);self.assertAlmostEqual(a['height_relief_p95_minus_p05'],0);self.assertAlmostEqual(compare(a,b,reg('a'),reg('b'))['normalized_top_height_mean_abs_difference'],0)
 def test_rounded_crown_vs_block(self):
  a=run(mesh(lambda x,z:.3));b=run(mesh(lambda x,z:.2+.2*math.sin(math.pi*x)*math.sin(math.pi*z)));self.assertGreater(b['center_median_minus_border_median'],.07);self.assertGreater(b['height_relief_p95_minus_p05'],.12);self.assertAlmostEqual(a['center_median_minus_border_median'],0);self.assertGreater(compare(a,b,reg('a'),reg('b'))['normalized_top_height_mean_abs_difference'],.03)
 def test_holes_dip_under_support(self):
  a=run(mesh(lambda x,z:.5));b=run(mesh(lambda x,z:.5,omit=lambda i,j:2<=i<=5 and 2<=j<=5));self.assertAlmostEqual(a['hit_fraction'],1);self.assertLess(b['hit_fraction'],.92);self.assertEqual(compare(a,b,reg('a'),reg('b'))['footprint_jaccard'],b['hit_fraction']);c=run(mesh(lambda x,z:.2)+mesh(lambda x,z:.5,omit=lambda i,j:2<=i<=5 and 2<=j<=5),[[0,.3,0],[1,.8,1]]);self.assertEqual(c['hit_count'],b['hit_count'])
 def test_slice_and_top(self):
  a=run(mesh(lambda x,z:.2)+mesh(lambda x,z:.6),[[0,.1,0],[1,.4,1]]);self.assertAlmostEqual(a['height_p50'],.2);b=run(mesh(lambda x,z:.2)+mesh(lambda x,z:.6));self.assertAlmostEqual(b['height_p50'],.6)
 def test_empty_and_vertical(self):
  a=run([((.5,.1,0),(.5,.8,1),(.5,.1,1))]);self.assertEqual(a['hit_count'],0);self.assertIsNone(a['height_p50']);self.assertIsNone(compare(a,a,reg('a'),reg('b'))['footprint_jaccard'])
 def test_invariant_translation_scale_normalized(self):
  t=mesh(lambda x,z:.2+.2*x);a=run(t);u=[tuple((v[0]*2+5,v[1]*3-2,v[2]*2-4) for v in q) for q in t];bounds=[[5,-2,-4],[7,1,-2]];b=run(u,bounds);self.assertAlmostEqual(compare(a,b,reg('a'),reg('b',bounds))['normalized_top_height_mean_abs_difference'],0)
 def test_contract_guards(self):
  c=dict(schema=SCHEMA,asset_sha256='0'*64,regions=[reg('a'),reg('b')],pairs=[['a','b']]);validate(c)
  for mutation in (lambda z:z.update(scale=1),lambda z:z['regions'][0].update(rotation=[0,0,0]),lambda z:z['regions'][0].update(grid=[True,32]),lambda z:z['regions'][0].update(bounds=[[0,float('nan'),0],[1,1,1]]),lambda z:z['regions'][0].update(bounds=[[0,0,0],[10**1000,1,1]]),lambda z:z['regions'][0].update(id='b'),lambda z:z['pairs'].append(['b','a']),lambda z:z['regions'][0].update(grid=[4,5])):
   x=copy.deepcopy(c);mutation(x)
   with self.assertRaises(ValueError):validate(x)
 def test_glb_identity_integration(self):
  # Build a tiny local uncompressed identity GLB; no furniture asset or engine is involved.
  binary=struct.pack('<18f',0,.3,0,1,.3,0,1,.3,1,0,.3,0,1,.3,1,0,.3,1)
  doc={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'name':'plate','primitives':[{'attributes':{'POSITION':0}}]}],'buffers':[{'byteLength':len(binary)}],'bufferViews':[{'buffer':0,'byteLength':len(binary)}],'accessors':[{'bufferView':0,'componentType':5126,'count':6,'type':'VEC3'}]}
  def emit(f):
   x=json.dumps(doc,separators=(',',':')).encode();x+=b' '*(-len(x)%4);f.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(x)+8+len(binary))+struct.pack('<I4s',len(x),b'JSON')+x+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'a.glb';emit(f);c=dict(schema=SCHEMA,asset_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),regions=[reg('plate')]);out=analyze(f,c);self.assertEqual(out['regions']['plate']['hit_count'],1024);self.assertEqual(out['regions']['plate']['bounds'],B);self.assertAlmostEqual(out['regions']['plate']['height_p50'],.3)
   doc['nodes'][0]['translation']=[0,.1,0];emit(f)
   with self.assertRaisesRegex(ValueError,'digest mismatch'):analyze(f,c)
   c['asset_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
   with self.assertRaisesRegex(ValueError,'identity transform'):analyze(f,c)
   with patch('mesh_region_topography_pinned.MAX_GLB_BYTES',1):
    with self.assertRaisesRegex(ValueError,'byte budget'):analyze(f,c)
 def test_sampling_and_normalization_limitations(self):
  # A 2 mm slit specifically between 32 centers has no hit deficit at 32; a 65 center grid sees it.
  def rect(x0,x1):
   a,b,c,d=(x0,.3,0),(x1,.3,0),(x1,.3,1),(x0,.3,1);return [(a,b,c),(a,c,d)]
  slit=rect(0,.499)+rect(.501,1);a=run(slit,g=[32,32]);b=run(slit,g=[65,65]);self.assertEqual(a['hit_fraction'],1);self.assertLess(b['hit_fraction'],1)
  top=mesh(lambda x,z:.3);a=run(top);b=run(top,[[0,0,0],[1,.5,1]]);self.assertAlmostEqual(compare(a,b,reg('a'),reg('b',[[0,0,0],[1,.5,1]]))['normalized_top_height_mean_abs_difference'],.3)
  c=run(top+mesh(lambda x,z:.1));self.assertEqual(a['height_grid'],c['height_grid'])
 def test_predecode_triangle_budget(self):
  from types import SimpleNamespace
  g=SimpleNamespace(meshes={'m':{'primitives':[{'attributes':{'POSITION':0},'indices':1}]}},document={'accessors':[{'count':3},{'count':3000003}]})
  with self.assertRaises(ValueError):declared_triangles(g,'m')
  g.document['accessors']=[{'count':3000001,'type':'VEC3','componentType':5126},{'count':3}]
  self.assertEqual(declared_triangles(g,'m'),1)
  with self.assertRaises(ValueError):declared_positions(g,'m')
 def test_contract_snapshot_and_hash(self):
  c=dict(schema=SCHEMA,asset_sha256='0'*64,regions=[reg('a')]);validate(c)
  for bad in (None,'abc','F'*64):
   x=copy.deepcopy(c);x['asset_sha256']=bad
   with self.assertRaises(ValueError):validate(x)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'c.json';raw=json.dumps(c,indent=2).encode();f.write_bytes(raw);a,h=load_contract(f);self.assertEqual(h,hashlib.sha256(raw).hexdigest());self.assertEqual(canonical_hash(a),canonical_hash(c))
   f.write_text('{"schema":"a","schema":"b"}',encoding='utf8')
   with self.assertRaisesRegex(ValueError,'duplicate JSON key'):load_contract(f)
 def test_budget(self):
  with self.assertRaises(ValueError):probe(mesh(lambda x,z:.5),B,G,{'triangle_scans':6000000,'probe_checks':0})
  with self.assertRaises(ValueError):probe(mesh(lambda x,z:.5),B,G,{'triangle_scans':0,'probe_checks':20000000})
if __name__=='__main__':unittest.main()
