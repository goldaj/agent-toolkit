import json,struct,pathlib,tempfile,unittest,math
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scene-3d"))
from mesh_finish_profile import audit,GLB

def fixture(path,colors,code,fmt,typ,norm,stride=None,offset=0,sparse=False):
    n=len(colors);buf=bytearray();views=[];access=[]
    def add(rows,fmt,comp,typ,norm=False,stride=None,offset=0):
        while len(buf)%4:buf.append(0)
        off=len(buf);f=struct.Struct('<'+fmt);size=f.size;stride=stride or size;buf.extend(b'\0'*offset)
        for row in rows:
            buf.extend(f.pack(*row));buf.extend(b'\0'*(stride-size))
        view={'buffer':0,'byteOffset':off,'byteLength':len(buf)-off}
        if stride!=size:view['byteStride']=stride
        views.append(view);a={'bufferView':len(views)-1,'byteOffset':offset,'componentType':comp,'count':len(rows),'type':typ}
        if norm:a['normalized']=True
        access.append(a);return len(access)-1
    p=add([(0,0,0),(1,0,0),(0,1,0)],'3f',5126,'VEC3');a=add(colors,fmt,code,typ,norm,stride,offset)
    while len(buf)%4:buf.append(0)
    g={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(buf)}],'bufferViews':views,'accessors':access,'meshes':[{'name':'mesh','primitives':[{'attributes':{'POSITION':p,'COLOR_0':a}}]}],'nodes':[{'mesh':0}],'scenes':[{'nodes':[0]}],'scene':0}
    if sparse:access[a]['sparse']={'count':1}
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

class ColorAttributeTests(unittest.TestCase):
    def check(self,*args,**kwargs):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'a.glb';fixture(p,*args,**kwargs);return audit(GLB(p))['mesh'][0]['attributes']['COLOR_0']
    def test_float(self):
        q=self.check([(0,.25,1),(.5,.25,0),(1,.25,.5)],5126,'3f','VEC3',False)
        self.assertEqual(q['value_diagnostic'],'float32_decoded');self.assertEqual(q['color_channels']['r']['distinct_values'],3);self.assertEqual(q['color_channels']['g']['range']['median'],.25);self.assertNotIn('a',q['color_channels'])
    def test_uint8_interleaved(self):
        q=self.check([(0,64,255,255),(128,64,0,255),(255,64,128,255)],5121,'4B','VEC4',True,8,4)
        self.assertEqual(q['value_diagnostic'],'normalized_uint8_decoded');self.assertAlmostEqual(q['color_channels']['r']['range']['median'],128/255);self.assertEqual(q['color_channels']['a']['range']['max'],1)
    def test_uint16_interleaved(self):
        q=self.check([(0,16384,65535),(32768,16384,0),(65535,16384,32768)],5123,'3H','VEC3',True,12,4)
        self.assertEqual(q['value_diagnostic'],'normalized_uint16_decoded');self.assertAlmostEqual(q['color_channels']['r']['range']['median'],32768/65535);self.assertNotIn('a',q['color_channels'])
    def test_outside_unit_range(self):
        q=self.check([(-.1,.25,1,1),(.5,1.1,0,1),(1,.25,.5,1)],5126,'4f','VEC4',False)
        self.assertEqual(q['color_channels']['r']['outside_unit_interval'],1);self.assertEqual(q['color_channels']['g']['outside_unit_interval'],1)
    def test_nan_rejected(self):
        with self.assertRaisesRegex(ValueError,'nonfinite color'):self.check([(math.nan,.25,1),(.5,.25,0),(1,.25,.5)],5126,'3f','VEC3',False)
    def test_invalid_uint_non_normalized(self):
        with self.assertRaisesRegex(ValueError,'invalid COLOR'):self.check([(0,64,255),(128,64,0),(255,64,128)],5121,'3B','VEC3',False)
    def test_sparse_not_evaluated(self):
        q=self.check([(0,.25,1),(.5,.25,0),(1,.25,.5)],5126,'3f','VEC3',False,sparse=True)
        self.assertEqual(q['value_diagnostic'],'not_evaluated');self.assertNotIn('color_channels',q)
    def test_unaligned_uint16_storage(self):
        with self.assertRaisesRegex(ValueError,'unaligned color storage'):self.check([(0,16384,65535),(32768,16384,0),(65535,16384,32768)],5123,'3H','VEC3',True,12,1)
if __name__=='__main__':unittest.main()
