"""Synthetic mount placement witnesses; no consumer assets."""
import json, tempfile,sys,unittest,subprocess,copy
from pathlib import Path
from test_mesh_intersections import fixture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scene-3d'))
from ceiling_mount_probe import audit,candidate_offsets
from mesh_intersections import GLB

def plane(x0,x1,z0,z1,y):
    a,b,c,d=(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)
    return [(a,b,c),(a,c,d)]

def wall(x,y0,y1,z0,z1):
    a,b,c,d=(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)
    return [(a,b,c),(a,c,d)]

def shell():
    # Broad top cap at y=1.003; lower body side straddles a crossing plane at origin.
    return plane(-.09,.09,-.09,.09,1.003)+wall(-.09,.1,1.003,-.09,.09)+wall(.09,.1,1.003,-.09,.09)+[( (-.09,.1,-.09),(.09,.1,-.09),(.09,1.003,-.09) )]

def spec(id,mesh,translation=None):
    return {'id':id,'mesh':mesh,'translation':translation or [0,0,0],'yaw':0}

class Mount(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name)/'synthetic.glb';self.p.write_bytes(fixture([('Mount',shell()),('Ceiling',plane(-1,1,-1,1,1)),('Beam',wall(0,.3,.85,-.12,.12)),('Small',plane(-.03,.03,-.03,.03,1))]));self.g=GLB(self.p)
        self.ct={'schema':'ceiling-mount-probe/1','mount':spec('mount','Mount'),'surfaces':[spec('ceiling','Ceiling')],'support_ids':['ceiling'],'parameters':{'step':.10,'max_offset':.3}}
    def tearDown(self):self.d.cleanup()
    def test_existing_mount(self):
        r=audit(self.g,self.ct);c=r['candidate'];self.assertEqual(c['offset'],[0,0]);self.assertEqual(c['support_id'],'ceiling');self.assertAlmostEqual(c['anchor_support'][0]['embed'],.003);self.assertEqual(c['unexplained_crossings'],0)
    def test_obstacle_crosses_body(self):
        self.ct['surfaces'].append(spec('beam','Beam'));r=audit(self.g,self.ct);self.assertEqual(r['attempts'][0]['status'],'strict_crossing_outside_mount');self.assertIsNotNone(r['candidate']);self.assertGreater(sum(x*x for x in r['candidate']['offset']),0)
    def test_missed_support(self):
        self.ct['surfaces'][0]['translation']=[0,.15,0];r=audit(self.g,self.ct);self.assertIsNone(r['candidate']);self.assertTrue(all(x['status']=='no_declared_support_in_embed_band' for x in r['attempts']))
    def test_samples_and_support_id(self):
        self.ct['surfaces']=[spec('small','Small')];self.ct['support_ids']=['small'];self.ct['cap_samples']=[[0,0],[.07,0],[-.07,0]];r=audit(self.g,self.ct);self.assertIsNone(r['candidate'])
        self.ct['surfaces'].append(spec('ceiling','Ceiling'));self.ct['support_ids'].append('ceiling');r=audit(self.g,self.ct);self.assertEqual(r['candidate']['support_id'],'ceiling');self.assertEqual(len(r['candidate']['anchor_support']),3)
    def test_strict_schema(self):
        for b in ({'scale':[1,1,1]},{'rotation':[0,0,0,1]}):
            c=copy.deepcopy(self.ct);c['mount'].update(b)
            with self.assertRaisesRegex(ValueError,'unknown rigid'):audit(self.g,c)
        c=copy.deepcopy(self.ct);c['support_ids']=['missing']
        with self.assertRaisesRegex(ValueError,'unknown or duplicate'):audit(self.g,c)
        c=copy.deepcopy(self.ct);c['cap_samples']=[[.5,0]]
        with self.assertRaisesRegex(ValueError,'outside declared'):audit(self.g,c)
    def test_anchor_must_hit_mount_cap(self):
        c=copy.deepcopy(self.ct);c['cap_samples']=[[.14,0]]
        with self.assertRaisesRegex(ValueError,'no mount surface'):audit(self.g,c)
        c['cap_samples']=[[.02,0]];r=audit(self.g,c);self.assertAlmostEqual(r['mount_cap_witnesses'][0]['mount_y'],1.003)
    def test_nonplanar_cap_uses_local_sample_height(self):
        # Cap max1.004 at x<0; lower section y1.000 at x>0. A ceiling at 1.003
        # appears embedded if compared to global max, yet leaves 3mm at lower anchor.
        self.p.write_bytes(fixture([('Mount',plane(-.10,-.01,-.08,.08,1.004)+plane(.01,.10,-.08,.08,1.000)),('Ceiling',plane(-1,1,-1,1,1.003))]));g=GLB(self.p)
        c=copy.deepcopy(self.ct);c['cap_samples']=[[-.05,0],[.05,0]];r=audit(g,c);self.assertIsNone(r['candidate'])
        self.p.write_bytes(fixture([('Mount',plane(-.10,-.01,-.08,.08,1.004)+plane(.01,.10,-.08,.08,1.000)),('Ceiling',plane(-.10,-.01,-.08,.08,1.003)+plane(.01,.10,-.08,.08,.999))]));g=GLB(self.p)
        r=audit(g,c);self.assertEqual(r['candidate']['offset'],[0,0]);self.assertEqual(len(r['candidate']['anchor_support']),2)
        for h in r['candidate']['anchor_support']:self.assertAlmostEqual(h['embed'],.001,places=5)
    def test_grid(self):
        x=candidate_offsets(.1,.2);self.assertEqual(x[0],(0,0));self.assertEqual(len(x),13);self.assertTrue(all(a*a+b*b<=.0400001 for a,b in x))
    def test_cli_no_overwrite(self):
        c=Path(self.d.name)/'contract.json';c.write_text(json.dumps(self.ct),'utf-8');out=Path(self.d.name)/'out.json';script=Path(__file__).resolve().parents[1]/'scene-3d/ceiling_mount_probe.py';cmd=[sys.executable,str(script),str(self.p),str(c),'--out',str(out)];r=subprocess.run(cmd,capture_output=True,check=True);j=json.loads(r.stdout);self.assertEqual(j,json.loads(out.read_bytes()));self.assertIn('asset_sha256',j);self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
if __name__=='__main__':unittest.main()
