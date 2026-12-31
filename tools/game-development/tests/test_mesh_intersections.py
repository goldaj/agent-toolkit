"""Offline geometry fixtures for the strict mesh intersection diagnostic."""
from copy import deepcopy
from pathlib import Path
import tempfile
import json
import struct
import subprocess
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene-3d"))
from mesh_intersections import audit, crossings, components, GLB
import mesh_intersections as module


A=((0.,0.,0.),(2.,0.,0.),(0.,2.,0.))
B=((.3,.3,-1.),(.3,.3,1.),(.3,1.3,1.))


def fixture(meshes, translated=False):
    data=b""
    doc={"asset":{"version":"2.0"},"buffers":[],"bufferViews":[],"accessors":[],"meshes":[],"nodes":[],"scenes":[{"nodes":[]}],"scene":0}
    for idx,(name,triangles) in enumerate(meshes):
        pts=[p for t in triangles for p in t]
        raw=b"".join(struct.pack("<3f",*p) for p in pts)
        doc["bufferViews"].append({"buffer":0,"byteOffset":len(data),"byteLength":len(raw)})
        data+=raw
        doc["accessors"].append({"bufferView":idx,"count":len(pts),"type":"VEC3","componentType":5126})
        doc["meshes"].append({"name":name,"primitives":[{"attributes":{"POSITION":idx}}]})
        node={"mesh":idx}
        if translated and idx==1:node["translation"]=[0.,0.,1.]
        doc["nodes"].append(node)
        doc["scenes"][0]["nodes"].append(idx)
    doc["buffers"]=[{"byteLength":len(data)}]
    raw=json.dumps(doc).encode()
    raw+=b" "*(-len(raw)%4)
    data+=b"\0"*(-len(data)%4)
    return struct.pack("<4sIIII",b"glTF",2,28+len(raw)+len(data),len(raw),0x4E4F534A)+raw+struct.pack("<I4s",len(data),b"BIN\0")+data


class MeshIntersectionTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.path=self.root/"scene.glb"
        self.path.write_bytes(fixture([("structure",[A]),("furniture",[B])]))
        self.cfg={"schema":"mesh-intersections/1","pairs":[{"a":"structure","b":"furniture"}]}

    def run_audit(self, cfg=None):
        return audit(GLB(self.path),cfg or self.cfg)

    def test_strict_crossing(self):
        self.assertTrue(list(crossings(A,B)))
        self.assertEqual(self.run_audit()["unexplained_crossings"],1)

    def test_disjoint(self):
        far=tuple((x+10,y,z) for x,y,z in B)
        self.path.write_bytes(fixture([("structure",[A]),("furniture",[far])]))
        result=self.run_audit()
        self.assertEqual(result["unexplained_crossings"],0)
        self.assertEqual(result["pairs"][0]["candidate_triangle_pairs"],0)

    def test_coplanar_and_touching_not_crossing(self):
        self.assertEqual(list(crossings(A,A)),[])
        touching=((.3,.3,0.),(.3,.3,1.),(.3,1.3,1.))
        self.assertEqual(list(crossings(A,touching)),[])

    def test_region_filter(self):
        self.cfg["pairs"][0]["region"]=[[1.5,1.5,-1],[2,2,1]]
        self.assertEqual(self.run_audit()["unexplained_crossings"],0)

    def test_allowed_documented(self):
        self.cfg["pairs"][0]["allowed"]=[{"region":[[-1,-1,-1],[2,2,2]],"reason":"Intentional fixture join"}]
        r=self.run_audit()
        self.assertEqual(r["unexplained_crossings"],0)
        self.assertEqual(r["allowed_crossings"],1)
        self.assertEqual(r["pairs"][0]["allowed"][0]["crossings"],1)
        self.cfg["pairs"][0]["allowed"][0]["reason"]=""
        with self.assertRaises(ValueError):self.run_audit()

    def test_partial_exemption_not_pass(self):
        self.cfg["pairs"][0]["allowed"]=[{"region":[[.29,.29,-.1],[.31,.31,.1]],"reason":"One endpoint intentionally touches"}]
        r=self.run_audit()
        self.assertEqual(r["unexplained_crossings"],1)
        self.assertEqual(r["allowed_crossings"],0)

    def test_duplicate_pair_and_transformed_node_rejected(self):
        c=deepcopy(self.cfg)
        c["pairs"].append({"b":"structure","a":"furniture"})
        with self.assertRaises(ValueError):self.run_audit(c)
        self.path.write_bytes(fixture([("structure",[A]),("furniture",[B])],translated=True))
        with self.assertRaises(ValueError):self.run_audit()

    def test_components_weld_and_broad_phase(self):
        linked=((0.,0.,0.),(-1.,0.,0.),(0.,-1.,0.))
        far=tuple((x+10,y,z) for x,y,z in A)
        self.assertEqual(len(components([A,linked,far],1e-5)),2)
        # Sparse geometry, 1000 disconnected far-apart pairs.
        left=[tuple((x+i*4,y,z) for x,y,z in A) for i in range(1000)]
        right=[tuple((x+i*4,y,z+10) for x,y,z in B) for i in range(1000)]
        self.path.write_bytes(fixture([("structure",left),("furniture",right)]))
        r=self.run_audit()
        self.assertEqual(r["pairs"][0]["component_pairs"],0)
        self.assertEqual(r["pairs"][0]["candidate_triangle_pairs"],0)

    def test_cli_status_and_fingerprint(self):
        path=self.root/"contract.json"
        path.write_text(json.dumps(self.cfg),encoding="utf-8")
        args=[sys.executable,"-B",module.__file__,str(self.path),str(path)]
        r=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(r.returncode,1)
        self.assertEqual(len(json.loads(r.stdout)["asset_sha256"]),64)
        self.cfg["pairs"][0]["allowed"]=[{"region":[[-1,-1,-1],[2,2,2]],"reason":"Intentional fixture join"}]
        path.write_text(json.dumps(self.cfg),encoding="utf-8")
        self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)


if __name__=="__main__":
    unittest.main()
