import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL=Path(__file__).resolve().parents[1]/'scene-3d'
sys.path.insert(0,str(TOOL))
from mesh_silhouette_lod import compare,validate


def box():
    return {'vertices':[[x,y,z] for x,y,z in [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]], 'triangles':[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]]}

class LODTests(unittest.TestCase):
    def test_equal_identity(self):
        x=compare(box(),box());self.assertEqual(x['min_iou'],1);self.assertEqual(x['evaluated_views'],16);self.assertFalse(x['automatic_verdict'])
    def test_tessellation_only(self):
        A=box();B=box();B['vertices'].append([.5,.5,0]);B['triangles']=[[0,1,8],[1,2,8],[2,3,8],[3,0,8]]+B['triangles'][2:];x=compare(B,A);self.assertAlmostEqual(x['triangle_reduction'],2/14);self.assertGreater(x['min_iou'],.98);self.assertEqual(x['bounds_max_abs_delta'],0)
    def test_translation_not_aligned_away(self):
        A=box();B=box();B['vertices']=[[p[0]+2,p[1],p[2]] for p in B['vertices']];x=compare(A,B,views=[(0,0)]);self.assertEqual(x['min_iou'],0);self.assertEqual(x['bounds_max_abs_delta'],2)
    def test_reduction_not_identity_score(self):
        A=box();B=box();B['vertices']=[[p[0]*.5,p[1],p[2]] for p in B['vertices']];x=compare(A,B);self.assertLess(x['min_iou'],.8);self.assertEqual(x['triangle_reduction'],0)
    def test_up_axis_equivalent(self):
        A=box();B=box();B['vertices'][2]=[1,.9,.1]; x=compare(A,B,up='z');rot=lambda o:{'vertices':[[p[0],p[2],-p[1]] for p in o['vertices']],'triangles':o['triangles']};y=compare(rot(A),rot(B),up='y');self.assertEqual(x['min_iou'],y['min_iou'])
    def test_invalid_inputs(self):
        for bad in ([0,1,9],[0,1,True],[0,1,1.5]):
            A=box();A['triangles'][0]=bad
            with self.assertRaisesRegex(ValueError,'triangle index'):validate(A)
        A=box();A['vertices'][0][0]=float('nan')
        with self.assertRaisesRegex(ValueError,'vertex'):validate(A)
    def test_unused_vertices(self):
        A=box();A['vertices'].append([99,0,0])
        with self.assertRaisesRegex(ValueError,'unused'):validate(A)
    def test_degenerate_accounted(self):
        A=box();B=box();B['triangles'].append([0,0,1]);x=compare(A,B);self.assertEqual(x['candidate_degenerate'],1);self.assertEqual(x['min_iou'],1)
    def test_view_and_viewport_validation(self):
        for kwargs in ({'views':[(0,0),(360,0)]},{'views':[(0,91)]},{'size':16},{'margin':float('nan')},{'up':'bad'}):
            with self.assertRaises(ValueError):compare(box(),box(),**kwargs)
    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.json';b=Path(d)/'b.json';o=Path(d)/'report.json';a.write_text(json.dumps(box()));b.write_text(json.dumps(box()));cmd=[sys.executable,'-B',str(TOOL/'mesh_silhouette_lod.py'),str(a),str(b),'--up','z','--out',str(o)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0); report=json.loads(o.read_text());self.assertEqual(report['reference_sha256'],report['candidate_sha256']);self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
if __name__=='__main__':unittest.main()
