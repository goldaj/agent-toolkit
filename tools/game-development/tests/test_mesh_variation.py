import json,struct,tempfile,unittest,copy,hashlib,sys,io,contextlib
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scene-3d'))
from mesh_variation import report,SCHEMA,json_strict,main

def fixture(path):
    # Two distinct accessor ids and layout (contiguous vs interleaved) preserve exact values.
    raw=bytearray();views=[];access=[]
    def positions(points,strided=False):
        start=len(raw)
        for p in points:raw.extend(struct.pack('<3f',*p));raw.extend(b'junk' if strided else b'')
        views.append({'buffer':0,'byteOffset':start,'byteLength':len(raw)-start,**({'byteStride':16} if strided else {})})
        access.append({'bufferView':len(views)-1,'componentType':5126,'count':3,'type':'VEC3'});return len(access)-1
    p=[(0,0,0),(1,0,0),(0,1,0)];a=positions(p);b=positions(p,True);c=positions([(0,0,0),(2,0,0),(0,1,0)])
    m=lambda n,i,k:{'name':n,'primitives':[{'attributes':{'POSITION':i},'material':k}]}
    meshes=[m('hero',a,0),m('copy-other-accessor',b,0),m('recolor',a,1),m('new-shape',c,0)]
    d={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(raw)}],'bufferViews':views,'accessors':access,'meshes':meshes,'materials':[{'pbrMetallicRoughness':{'baseColorFactor':[1,0,0,1]}},{'pbrMetallicRoughness':{'baseColorFactor':[0,0,1,1]}}]}
    j=json.dumps(d).encode();j+=b' '*(-len(j)%4);raw+=b'\0'*(-len(raw)%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(raw))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(raw),b'BIN\0')+raw)

def row(id,mesh,x,role='retail_stock'):
    return {'id':id,'mesh':mesh,'anchor':[x,0,0],'zone':'shop' if x<5 else 'living','role':role,'reason':'Declared fixture: matched shelf stock' if role=='retail_stock' else 'Declared role for test'}

class Variation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/'synthetic.glb';fixture(self.p)
        self.c={'schema':SCHEMA,'asset_sha256':hashlib.sha256(self.p.read_bytes()).hexdigest(),'zones':[{'id':'shop','bounds':[[-1,-1,-1],[5,1,1]]},{'id':'living','bounds':[[5,-1,-1],[12,1,1]]}],'instances':[row('a','hero',1),row('b','copy-other-accessor',3)]}
    def tearDown(self):self.tmp.cleanup()
    def test_exact_cross_accessor_stride(self):
        d=report(self.p,self.c);self.assertEqual(d['unique_full_payloads'],1);self.assertEqual(d['groups'][0]['category'],'declared_retail_stock_reuse');self.assertEqual(d['groups'][0]['zone_count'],1)
    def test_private_cross_zone(self):
        self.c['instances'].append(row('c','hero',8,'private_hero'));d=report(self.p,self.c);self.assertEqual(d['groups'][0]['category'],'private_hero_cross_zone_review');self.assertEqual(d['groups'][0]['zone_count'],2)
    def test_recolor_not_exact(self):
        self.c['instances'].append(row('c','recolor',8,'private_hero'));d=report(self.p,self.c);self.assertEqual(d['unique_full_payloads'],2);self.assertEqual(d['same_coordinates_different_payload'][0]['payload_variants'],2)
    def test_different_shape(self):
        self.c['instances'].append(row('c','new-shape',8));d=report(self.p,self.c);self.assertEqual(d['unique_full_payloads'],2);self.assertFalse(d['same_coordinates_different_payload'])
    def test_unknown_mesh(self):
        self.c['instances'][0]['mesh']='missing';self.assertRaises(ValueError,report,self.p,self.c)
    def test_id_duplicate(self):
        self.c['instances'][1]['id']='a';self.assertRaises(ValueError,report,self.p,self.c)
    def test_ambiguous_zone(self):
        self.c['zones'][1]['bounds'][0][0]=0;self.assertRaises(ValueError,report,self.p,self.c)
    def test_unassigned_zone(self):
        self.c['instances'][0]['anchor']=[-8,0,0];self.assertRaises(ValueError,report,self.p,self.c)
    def test_role_reason_required(self):
        self.c['instances'][0]['reason']='';self.assertRaises(ValueError,report,self.p,self.c)
    def test_wrong_zone(self):
        self.c['instances'][0]['zone']='living';self.assertRaises(ValueError,report,self.p,self.c)
    def test_no_mutation(self):
        d=copy.deepcopy(self.c);blob=self.p.read_bytes();report(self.p,self.c);self.assertEqual(self.c,d);self.assertEqual(self.p.read_bytes(),blob)
    def test_hash_mismatch(self):
        self.c['asset_sha256']='0'*64;self.assertRaises(ValueError,report,self.p,self.c)
    def test_unknown_instance_key(self):
        self.c['instances'][0]['scale']=[0,0,0];self.assertRaises(ValueError,report,self.p,self.c)
    def test_duplicate_json_key(self):self.assertRaises(ValueError,json_strict,'{"x":1,"x":2}')
    def change_document(self,fn):
        raw=self.p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+n]);fn(j);b=json.dumps(j).encode();b+=b' '*(-len(b)%4);binchunk=raw[20+n:];self.p.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(b)+len(binchunk))+struct.pack('<I4s',len(b),b'JSON')+b+binchunk);self.c['asset_sha256']=hashlib.sha256(self.p.read_bytes()).hexdigest()
    def test_position_count_not_triangle(self):
        self.change_document(lambda j:j['accessors'][0].update(count=2));self.assertRaises(ValueError,report,self.p,self.c)
    def test_position_normalized(self):
        self.change_document(lambda j:j['accessors'][0].update(normalized=True));self.assertRaises(ValueError,report,self.p,self.c)
    def test_skin(self):
        self.change_document(lambda j:j.update(skins=[{'joints':[0]}]));self.assertRaises(ValueError,report,self.p,self.c)
    def test_nan_position(self):
        raw=bytearray(self.p.read_bytes());n=struct.unpack_from('<I',raw,12)[0];struct.pack_into('<f',raw,28+n,float('nan'));self.p.write_bytes(raw);self.c['asset_sha256']=hashlib.sha256(self.p.read_bytes()).hexdigest();self.assertRaises(ValueError,report,self.p,self.c)
    def test_attribute_count_mismatch(self):
        def change(j):j['accessors'][2]['count']=2;j['meshes'][0]['primitives'][0]['attributes']['NORMAL']=2
        self.change_document(change);self.assertRaises(ValueError,report,self.p,self.c)
    def run_cli(self,contract):
        path=Path(self.tmp.name)/'contract.json';path.write_text(json.dumps(contract),'utf8')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):code=main([str(self.p),str(path)])
        return code,json.loads(out.getvalue()),path
    def test_huge_integer_coordinate_cli(self):
        self.c['instances'][0]['anchor'][0]=10**400
        code,d,_=self.run_cli(self.c);self.assertEqual(code,2);self.assertIn('anchor',d['error'])
    def test_raw_budget_cli(self):
        with patch('mesh_variation.MAX_CONTRACT',32):code,d,_=self.run_cli(self.c)
        self.assertEqual(code,2);self.assertIn('budget',d['error'])
    def test_oversize_text(self):
        self.c['instances'][0]['id']='x'*201;self.assertRaises(ValueError,report,self.p,self.c)
    def test_raw_sha_cli(self):
        code,d,path=self.run_cli(self.c);self.assertEqual(code,0);self.assertEqual(d['contract_raw_sha256'],hashlib.sha256(path.read_bytes()).hexdigest())
    def test_malformed_accessor_cli(self):
        self.change_document(lambda j:j['accessors'].__setitem__(0,[]));code,d,_=self.run_cli(self.c);self.assertEqual(code,2);self.assertIn('error',d)
    def test_invalid_index_count_cli(self):
        def change(j):j['meshes'][0]['primitives'][0]['indices']=0
        self.change_document(change);code,d,_=self.run_cli(self.c);self.assertEqual(code,2);self.assertIn('indices',d['error'])
if __name__=='__main__':unittest.main()
