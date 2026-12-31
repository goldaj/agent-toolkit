"""Synthetic geometric witnesses for explicit instance-to-instance contacts."""
import math
from pathlib import Path
import sys
import unittest
import tempfile,subprocess,json,copy
from test_mesh_intersections import fixture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scene-3d'))
from instance_support_gap import audit_target,world_mesh,world_point,audit,ProbeBudget
from mesh_intersections import bounds,GLB


def plane(x0,x1,z0,z1,y):
    a,b,c,d=(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)
    return [(a,b,c),(a,c,d)]


def support(sid,tris):
    return sid,bounds([p for t in tris for p in t]),[(k,*bounds(t),t) for k,t in enumerate(tris)]


class Contacts(unittest.TestCase):
    def test_right_handed_yaw(self):
        p=world_point((2,0,1),(3,4,5),math.pi/2)
        self.assertAlmostEqual(p[0],4);self.assertAlmostEqual(p[1],4);self.assertAlmostEqual(p[2],3)
        self.assertEqual(world_point((2,0,1),(3,4,5),0),(5,4,6))
        p=world_point((2,0,1),(3,4,5),math.pi)
        self.assertAlmostEqual(p[0],1);self.assertAlmostEqual(p[2],4)

    def test_millimetres_and_elevated_rotated_support(self):
        f=world_mesh(plane(-1,1,-.4,.4,0),(3,5,7),math.pi/2)
        t=world_mesh(plane(-.2,.2,-.15,.15,0),(3,5.002,7),math.pi/2)
        x=audit_target(t,[support('floor',f)])
        self.assertAlmostEqual(x['center']['hit']['gap'],.002);self.assertEqual(x['classification'],'near_contact_observed');self.assertEqual(x['coverage'],1)
        raised=world_mesh(t,(0,.02,0),0);x=audit_target(raised,[support('floor',f)])
        self.assertEqual(x['classification'],'sampled_gap');self.assertAlmostEqual(x['min_gap'],.022)

    def test_wrong_yaw_and_missing_support(self):
        f=world_mesh(plane(-1,1,-.2,.2,0),(3,5,7),math.pi/2)
        t=world_mesh(plane(-.1,.1,-.1,.1,0),(3,5.001,7.8),0)
        self.assertEqual(audit_target(t,[support('floor',f)])['coverage'],1)
        wrong=world_mesh(plane(-1,1,-.2,.2,0),(3,5,7),0)
        self.assertEqual(audit_target(t,[support('wrong',wrong)])['classification'],'no_sampled_support_within_probe')

    def test_overlap_and_partial_support(self):
        t=plane(-.3,.3,-.3,.3,1)
        x=audit_target(t,[support('overlap',plane(-1,1,-1,1,1.010))]);self.assertEqual(x['classification'],'sampled_negative_offset');self.assertAlmostEqual(x['max_gap'],-.010)
        partial=audit_target(t,[support('left',plane(-1,-.20,-1,1,1))]);self.assertEqual(partial['classification'],'partial_sample_coverage');self.assertLess(partial['coverage'],.5)

    def test_center_not_only_verdict(self):
        # Two lowest feet supported; central ray is through empty space.
        t=plane(-.4,-.2,-.2,.2,1)+plane(.2,.4,-.2,.2,1)
        f=plane(-.5,-.1,-.3,.3,1)+plane(.1,.5,-.3,.3,1)
        x=audit_target(t,[support('feet',f)]);self.assertIsNone(x['center']['hit']);self.assertEqual(x['coverage'],1);self.assertEqual(x['classification'],'near_contact_observed')

    def test_cli_and_contract_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scene.glb';p.write_bytes(fixture([('Cup',plane(-.1,.1,-.1,.1,0)),('Table',plane(-1,1,-.2,.2,0))]))
            c=Path(d)/'contract.json';out=Path(d)/'report.json';script=Path(__file__).resolve().parents[1]/'scene-3d/instance_support_gap.py'
            contract={'schema':'instance-support-gap/1','objects':[{'id':'cup','mesh':'Cup','translation':[3,5.002,7.8],'yaw':math.pi/2},{'id':'table','mesh':'Table','translation':[3,5,7],'yaw':math.pi/2}],'targets':['cup'],'support_ids':['table']};c.write_text(json.dumps(contract),'utf8')
            result=subprocess.run([sys.executable,str(script),str(p),str(c),'--out',str(out)],capture_output=True,check=True);data=json.loads(out.read_bytes());self.assertEqual(data,json.loads(result.stdout));self.assertEqual(data['targets']['cup']['classification'],'near_contact_observed');self.assertEqual(data['target_count'],1)
            with self.assertRaises(subprocess.CalledProcessError):subprocess.run([sys.executable,str(script),str(p),str(c),'--out',str(out)],capture_output=True,check=True)
            contract['support_ids']=['unknown'];c.write_text(json.dumps(contract),'utf8');r=subprocess.run([sys.executable,str(script),str(p),str(c)],capture_output=True);self.assertEqual(r.returncode,2)

    def test_strict_transform_and_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scene.glb';p.write_bytes(fixture([('Cup',plane(-.1,.1,-.1,.1,0)),('Table',plane(-1,1,-1,1,0))]));g=GLB(p)
            c={'schema':'instance-support-gap/1','objects':[{'id':'cup','mesh':'Cup','translation':[0,1.002,0],'role':'focal_props'},{'id':'table','mesh':'Table','translation':[0,1,0]}],'targets':['cup'],'support_ids':['table']}
            self.assertEqual(audit(g,c)['targets']['cup']['classification'],'near_contact_observed')
            for k,v in [('scale',[2,1,1]),('rotation',[0,0,0,1]),('matrix',[1]*16),('coordinateSystem','other')]:
                bad=copy.deepcopy(c);bad['objects'][0][k]=v
                with self.assertRaisesRegex(ValueError,'unknown object fields'):audit(g,bad)
            bad=copy.deepcopy(c);bad['unit']='cm'
            with self.assertRaisesRegex(ValueError,'unknown contract fields'):audit(g,bad)

    def test_target_override_and_self_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scene.glb';p.write_bytes(fixture([('Cup',plane(-.1,.1,-.1,.1,0)),('Table',plane(-1,1,-1,1,0))]));g=GLB(p)
            c={'schema':'instance-support-gap/1','objects':[{'id':'cup','mesh':'Cup','translation':[0,1.002,0]},{'id':'table','mesh':'Table','translation':[0,1,0]},{'id':'alternative','mesh':'Table','translation':[0,.98,0]}],'targets':['cup'],'support_ids':['cup','table']}
            self.assertEqual(audit(g,c)['targets']['cup']['center']['hit']['support_id'],'table')
            c['target_support_ids']={'cup':['alternative']};r=audit(g,c)['targets']['cup'];self.assertEqual(r['classification'],'sampled_gap');self.assertAlmostEqual(r['center']['hit']['gap'],.022)
            c['target_support_ids']={'cup':['cup']}
            with self.assertRaisesRegex(ValueError,'no support other than itself'):audit(g,c)

    def test_probe_budget_bound(self):
        t=plane(-.3,.3,-.3,.3,1);floor=support('floor',plane(-1,1,-1,1,1))
        budget=ProbeBudget(limit=1000);r=audit_target(t,[floor],budget=budget);self.assertEqual(r['classification'],'near_contact_observed');self.assertEqual(budget.used,3*(1+r['sample_count']))
        with self.assertRaisesRegex(ValueError,'probe work budget exceeded'):audit_target(t,[floor],budget=ProbeBudget(limit=2))

if __name__=='__main__':unittest.main()
