import copy, hashlib, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
import mesh_contact_batch as b
from test_mesh_projected_clearance import surface,make_glb,contract
class ContactTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.p=Path(self.temp.name)/'mesh.glb'
    def tearDown(self): self.temp.cleanup()
    def fixture(self,upper=None,mutate=None):
        self.p.write_bytes(make_glb([('support',surface()),('cover',upper if upper is not None else surface(y=lambda x,z:-.001,facing='down'))],mutate))
        h=b.a.digest(self.p);q=contract(h);q['upper']['facing']='down'
        p=dict(id='contact',relation='underside_contact',intent='intended 1 mm compression',lower=q['lower'],upper=q['upper'],roi_xz=q['roi_xz'],band_m=[-.002,.004],tolerance_m=1e-6,grid=[9,9])
        return dict(schema=b.SCHEMA,asset_sha256=h,toolkit_source_sha256=b.hashes(),pairs=[p])
    def test_exact_parity(self):
        c=self.fixture();r=b.analyze(self.p,c)['results'][0];q=r['contract'];a=b.a.analyze(self.p,q)
        self.assertEqual(r['analytic'],{k:a[k] for k in r['analytic']})
        self.assertEqual(r['coverage']['joint_hits'],81);self.assertEqual(r['observations'],['no_outside_band_witness_on_analytic_overlap'])
    def test_gap_and_clip(self):
        c=self.fixture(surface(y=lambda x,z:.006,facing='down'));self.assertIn('above_declared_band',b.analyze(self.p,c)['results'][0]['observations'])
        c=self.fixture(surface(y=lambda x,z:-.006,facing='down'));self.assertIn('below_declared_band',b.analyze(self.p,c)['results'][0]['observations'])
    def test_no_overlap(self):
        c=self.fixture(surface(2,0,3,1,facing='down'));r=b.analyze(self.p,c)['results'][0];self.assertEqual(r['coverage']['joint_hits'],0);self.assertIn('no_positive_area_assessment',r['observations'])
    def test_partial(self):
        c=self.fixture(surface(0,0,.5,1,facing='down'));r=b.analyze(self.p,c)['results'][0];self.assertTrue(0<r['coverage']['joint_hits']<81);self.assertIn('sampled_joint_coverage_incomplete',r['observations'])
    def test_duplicates_invalid(self):
        c=self.fixture()
        for key,value in [('grid',[True,9]),('band_m',[0,None]),('relation','bad'),('intent',''),('id','')]:
            q=copy.deepcopy(c);q['pairs'][0][key]=value
            with self.assertRaises(ValueError):b.analyze(self.p,q)
        q=copy.deepcopy(c);q['pairs']*=2
        with self.assertRaises(ValueError):b.analyze(self.p,q)
    def test_digest_and_transform(self):
        c=self.fixture();c['asset_sha256']='0'*64
        with self.assertRaises(ValueError):b.analyze(self.p,c)
        c=self.fixture(mutate=lambda d:d['nodes'][1].update(translation=[1,0,0]))
        with self.assertRaises(ValueError):b.analyze(self.p,c)
        c=self.fixture();c['toolkit_source_sha256']['scene_assets.py']='0'*64
        with self.assertRaises(ValueError):b.analyze(self.p,c)
    def test_dip(self):
        knots=[(0,.006),(.123,.006),(.124,-.004),(.125,.006),(1,.006)];ts=[]
        for (xa,ya),(xb,yb)in zip(knots,knots[1:]):ts+=surface(xa,0,xb,1,lambda x,z:ya+(yb-ya)*(x-xa)/(xb-xa),facing='up')
        c=self.fixture(ts);p=c['pairs'][0];p.update(relation='visible_top_clearance',band_m=[0,None],grid=[32,32]);p['upper']['facing']='up'
        r=b.analyze(self.p,c)['results'][0];self.assertEqual(r['coverage']['joint_hits'],1024);self.assertIn('below_declared_band',r['observations'])
    def test_dependency_shadow(self):
        with patch.object(b.a,"__file__",str(self.p)):
            with self.assertRaises(ValueError):b.hashes()
    def test_budget(self):
        c=self.fixture();p=c['pairs'][0];p['grid']=[65,65];c['pairs']=[dict(p,id=str(i))for i in range(16)]
        with self.assertRaises(ValueError):b.analyze(self.p,c)
    def test_cli_exclusive_and_duplicate(self):
        c=self.fixture();q=self.p.with_suffix('.json');o=self.p.with_name('out.json');q.write_text(json.dumps(c),encoding='utf8')
        args=[str(self.p),str(q),'--out',str(o)];self.assertEqual(b.main(args),0);raw=o.read_bytes();self.assertEqual(b.main(args),2);self.assertEqual(o.read_bytes(),raw)
        q.write_text('{"schema":"x","schema":"y"}',encoding='utf8');self.assertEqual(b.main(args),2)
if __name__=='__main__':unittest.main()
