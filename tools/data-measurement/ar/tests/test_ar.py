import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pose_delay as pd
import optical_metrics as om

def pose(ms, group=0, xyz=(0,0,0), axis=(0,0,1)):
    return [ms*pd.MS, group, list(xyz), list(axis)]

class DelayTests(unittest.TestCase):
    def test_distance_rotation_segment_and_tolerance(self):
        rows=[pose(0),pose(100,xyz=(.1,0,0),axis=(1,0,0)),
              pose(201,group=1),pose(301,group=1,xyz=(0,0,.2))]
        dist,ang=pd.measure(rows,100)
        self.assertEqual(dist,[10.,20.])
        self.assertEqual(ang,[90.,0.])
        self.assertEqual(pd.measure(rows, 40, 0),([],[]))
        self.assertEqual(pd.summary(dist),{"count":2,"median":15.,"p95":20.})
        self.assertIsNone(pd.summary([])["p95"])
    def test_sampling_boundary_and_invalid_delay(self):
        rows=[pose(0),pose(155,xyz=(0,.12,0))]
        self.assertEqual(pd.measure(rows,100)[0],[12.])
        self.assertEqual(pd.measure(rows,100,54)[0],[])
        with self.assertRaises(ValueError): pd.measure(rows,0)
    def test_input_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"poses.json"
            for rows in ([pose(0),pose(0)], [pose(0,group=2),pose(1,group=1)], [pose(0,axis=(0,0,0))], []):
                p.write_text(json.dumps(rows))
                with self.assertRaises(ValueError): pd.load_poses(p)
            rows=[pose(0),pose(100,xyz=(.1,0,0))]
            p.write_text(json.dumps(rows))
            self.assertEqual(pd.load_poses(p),rows)

class OpticalTests(unittest.TestCase):
    def test_floor_overlap_same_rotation_and_missing(self):
        # Column-major rotation extracted from a view matrix: look down.
        a=[1,0,0,0,0,0,1,0,0,-1,0]
        self.assertEqual(om.overlap((a,1,1),(a,1,1)),1)
        self.assertIsNone(om.overlap(None,(a,1,1)))
    def test_smear_scaling_and_coverage(self):
        t=om.MS; stamps=[0,32*t]; rotations={0:[0,0,1],32*t:[1,0,0]}
        original=om.calculate((10*t,100),rotations,stamps,16*t,1)
        self.assertAlmostEqual(original,math.sqrt(2)*1088*10/32)
        self.assertAlmostEqual(om.calculate((10*t,100),rotations,stamps,16*t,1,image_height_px=1088),original/2)
        self.assertIsNone(om.calculate((10*t,100),rotations,stamps,0,1))
        self.assertIsNone(om.calculate((200*t,100),rotations,stamps,16*t,1))
        with self.assertRaises(ValueError): om.calculate((10*t,100),rotations,stamps,16*t,1,image_height_px=0)

if __name__=="__main__": unittest.main()
