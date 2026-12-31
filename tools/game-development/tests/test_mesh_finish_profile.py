"""Synthetic GLB surface metadata and triangle/UV witnesses."""
from pathlib import Path
import unittest,tempfile,sys,json,struct,subprocess,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scene-3d'))
from mesh_finish_profile import GLB,audit

def fixture(uv=True,normal=True,uv_zero=False,normal_bad=False,normal_count=6,normalized=False):
    doc={'asset':{'version':'2.0'},'bufferViews':[],'accessors':[],'buffers':[],'meshes':[],'materials':[{'name':'fixture','pbrMetallicRoughness':{'roughnessFactor':.7,'metallicFactor':.2,'baseColorTexture':{'index':0}},'normalTexture':{'index':0}}],'textures':[{}], 'nodes':[],'scenes':[{'nodes':[0]}],'scene':0};data=bytearray()
    def add(rows,typ='5126',norm=False):
        c=len(rows[0]);f='f' if typ=='5126' else 'H';raw=b''.join(struct.pack('<'+f*c,*r) for r in rows);i=len(doc['bufferViews']);doc['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(raw)});data.extend(raw);access={'bufferView':i,'count':len(rows),'type':'VEC'+str(c),'componentType':int(typ)}
        if norm:access['normalized']=True
        doc['accessors'].append(access);return i
    attrs={'POSITION':add([(0.,0.,0.),(1.,0.,0.),(0.,1.,0.),(0.,0.,0.),(2.,0.,0.),(3.,0.,0.)])}
    if uv:attrs['TEXCOORD_0']=add(([(0,0)]*6 if uv_zero else [(0,0),(1,0),(0,1),(0,0),(1,0),(1,0)]),'5123' if normalized else '5126',normalized)
    if normal:attrs['NORMAL']=add([(0.,0.,2. if normal_bad else 1.)]*normal_count)
    doc['meshes']=[{'name':'test','primitives':[{'attributes':attrs,'material':0}]}];doc['nodes']=[{'mesh':0,'translation':[10,0,0]}];doc['buffers']=[{'byteLength':len(data)}];raw=json.dumps(doc).encode();raw+=b' '*(-len(raw)%4);data.extend(b'\0'*(-len(data)%4))
    return struct.pack('<4sIIII',b'glTF',2,28+len(raw)+len(data),len(raw),0x4e4f534a)+raw+struct.pack('<I4s',len(data),b'BIN\0')+data
class Tests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)/'mesh.glb'
 def report(self,**kw):self.p.write_bytes(fixture(**kw));return audit(GLB(self.p))['test'][0]
 def test_counts_material(self):
  r=self.report();self.assertEqual(r['triangles'],2);self.assertEqual(r['zero_area_triangles'],1);self.assertAlmostEqual(r['surface_area'],.5);self.assertEqual(r['local_dimensions'],[3,1,0]);self.assertEqual(r['material']['roughness_factor'],.7);self.assertEqual(r['material']['metallic_factor'],.2);self.assertTrue(r['texture_uv_sets_declared']['normal']);self.assertEqual(r['attributes']['NORMAL']['nonunit_vectors'],0);self.assertEqual(r['attributes']['TEXCOORD_0']['linear_uv_per_local_unit']['median'],1)
 def test_zero_uv(self):self.assertEqual(self.report(uv_zero=True)['attributes']['TEXCOORD_0']['zero_uv_triangles'],1)
 def test_normal_size(self):self.assertEqual(self.report(normal_bad=True)['attributes']['NORMAL']['nonunit_vectors'],6)
 def test_absence(self):
  r=self.report(uv=False,normal=False);self.assertFalse(r['texture_uv_sets_declared']['base_color']);self.assertNotIn('NORMAL',r['attributes'])
 def test_normalized_uv(self):self.assertEqual(self.report(normalized=True)['attributes']['TEXCOORD_0']['value_diagnostic'],'not_evaluated')
 def test_mismatch_and_thresholds(self):
  with self.assertRaises(ValueError):self.report(normal_count=3)
  self.report();g=GLB(self.p)
  for names in ([],['missing'],['test','test']):self.assertRaises(ValueError,audit,g,names)
  for t in (True,-1,float('nan')):self.assertRaises(ValueError,audit,g,None,t)
 def test_optional_layer_contract(self):
  self.report();r=audit(GLB(self.p),layer_uv="TEXCOORD_0")["test"][0]["attributes"]["TEXCOORD_0"]["explicit_integer_layer_x"]
  self.assertEqual(r["mixed_triangles"],2);self.assertEqual(r["triangles_by_layer"],{});self.assertRaises(ValueError,audit,GLB(self.p),None,1e-10,"NORMAL")
 def test_cli_no_gate(self):
  self.report(uv_zero=True);script=Path(__file__).resolve().parents[1]/'scene-3d/mesh_finish_profile.py';proc=subprocess.run([sys.executable,str(script),str(self.p),'--mesh','test'],capture_output=True,check=True);d=json.loads(proc.stdout);self.assertEqual(d['schema'],'mesh-finish-profile/1');self.assertIn('no transform',d['limitation']);self.assertEqual(d['meshes']['test'][0]['zero_area_triangles'],1)
if __name__=='__main__':unittest.main()
