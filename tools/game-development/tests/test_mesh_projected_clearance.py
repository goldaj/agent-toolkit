import copy
import hashlib
import json
import math
import struct
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scene-3d"))
from unittest.mock import patch
import mesh_projected_clearance as m


def surface(x0=0., z0=0., x1=1., z1=1., y=lambda x, z: 0., facing="up", diagonal=False):
    a, b, c, d = [(x, y(x,z), z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]
    tri = [(a,b,c),(a,c,d)] if not diagonal else [(a,b,d),(b,c,d)]
    return [t[::-1] if facing == "up" else t for t in tri]


def contract(digest="0"*64):
    return dict(schema=m.SCHEMA, asset_sha256=digest, axes="Y-up/XZ", units="m",
                lower={"mesh":"support","component":0,"facing":"up","purpose":"support top"},
                upper={"mesh":"cover","component":0,"facing":"up","purpose":"visible cover top"},
                roi_xz=[[0.,0.],[1.,1.]], minimum_clearance_m=.002, height_tolerance_m=1e-6)


def make_glb(meshes, mutate=None):
    binary = bytearray()
    bviews, accessors, data_meshes = [], [], []
    for name, tris in meshes:
        coords = [v for t in tris for v in t]
        raw = b"".join(struct.pack("<3f", *v) for v in coords)
        pos = len(accessors)
        bviews.append({"buffer":0, "byteOffset":len(binary), "byteLength":len(raw)})
        accessors.append({"bufferView":len(bviews)-1,"componentType":5126,"count":len(coords),"type":"VEC3"})
        binary.extend(raw)
        raw = struct.pack("<" + "H"*len(coords), *range(len(coords)))
        bviews.append({"buffer":0,"byteOffset":len(binary),"byteLength":len(raw)})
        accessors.append({"bufferView":len(bviews)-1,"componentType":5123,"count":len(coords),"type":"SCALAR"})
        binary.extend(raw); binary.extend(b"\0" * (-len(binary)%4))
        data_meshes.append({"name":name,"primitives":[{"attributes":{"POSITION":pos},"indices":pos+1,"mode":4}]})
    doc = {"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":list(range(len(meshes)))}],
           "nodes":[{"mesh":i,"name":n}for i,(n,_)in enumerate(meshes)],
           "meshes":data_meshes,"accessors":accessors,"bufferViews":bviews,"buffers":[{"byteLength":len(binary)}]}
    if mutate:
        mutate(doc)
    j=json.dumps(doc).encode()
    j+=b" "*(-len(j)%4)
    return struct.pack("<4sII",b"glTF",2,12+8+len(j)+8+len(binary))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(binary),b"BIN\0")+binary


class ClearanceTests(unittest.TestCase):
    def assertNear(self, a, b, places=10):
        self.assertAlmostEqual(a,b,places=places)

    def test_constant_parallel_and_area_invariance(self):
        for diagonal in (False,True):
            r=m.compare(surface(),surface(y=lambda x,z:.006,diagonal=diagonal),contract())
            self.assertNear(r["minimum_witness"]["clearance_m"],.006)
            self.assertNear(r["maximum_witness"]["clearance_m"],.006)
            self.assertNear(r["pair_sum_projected_area_m2"],1.)
            self.assertEqual(r["pairs_below_minimum_minus_tolerance"],0)
            self.assertFalse(r["no_positive_area_overlap"])

    def test_analytic_crossing_area(self):
        c=contract();c["minimum_clearance_m"]=0.
        eps=c["height_tolerance_m"]
        r=m.compare(surface(),surface(y=lambda x,z:x-.5,diagonal=True),c)
        self.assertNear(r["minimum_witness"]["clearance_m"],-.5)
        self.assertNear(r["maximum_witness"]["clearance_m"],.5)
        self.assertNear(r["pair_sum_negative_beyond_tolerance_area_m2"],.5-eps)
        self.assertNear(r["pair_sum_below_minimum_minus_tolerance_area_m2"],.5-eps)

    def test_narrow_dip_unseen_by_32_grid(self):
        # A triangular dip between regular sample centers; two linear strips.
        knots=[(0.,.006),(.123,.006),(.124,-.004),(.125,.006),(1.,.006)]
        upper=[]
        for (xa,ya),(xb,yb) in zip(knots,knots[1:]):
            upper.extend(surface(xa,0,xb,1,lambda x,z:ya+(yb-ya)*(x-xa)/(xb-xa)))
        self.assertFalse(any(.123 < (i+.5)/32 < .125 for i in range(32)))
        r=m.compare(surface(),upper,contract())
        self.assertNear(r["minimum_witness"]["clearance_m"],-.004)
        self.assertNear(r["minimum_witness"]["xz"][0],.124)
        # negative interval width .0008 at threshold 0 (minus documented epsilon)
        self.assertNear(r["pair_sum_negative_beyond_tolerance_area_m2"],.0007998)
        self.assertGreater(r["pairs_negative_beyond_tolerance"],0)

    def test_overlap_vertex_newly_created_at_crossing_edges(self):
        # The lower x>=z triangle and upper x+z>=1 triangle intersect at (.5,.5).
        # Minimum x of their intersection is .5; not an original vertex.
        lower=[((0,0,0),(1,0,1),(1,0,0))]  # up
        upper=[((0,-.8,1),(1,.2,1),(1,.2,0))]  # up, y=x-.8
        self.assertLess(m.orient(*[(p[0],p[2])for p in lower[0]]),0)
        self.assertLess(m.orient(*[(p[0],p[2])for p in upper[0]]),0)
        r=m.compare(lower,upper,contract())
        self.assertNear(r["minimum_witness"]["clearance_m"],-.3)
        self.assertEqual(r["minimum_witness"]["xz"],[.5,.5])
        self.assertNear(r["pair_sum_projected_area_m2"],.25)

    def test_roi_excludes_drape(self):
        upper=surface(0,0,.8,1,lambda x,z:.006)+surface(.8,0,1,1,lambda x,z:-.02)
        c=contract();c["roi_xz"]=[[.1,.1],[.7,.9]]
        r=m.compare(surface(),upper,c)
        self.assertNear(r["minimum_witness"]["clearance_m"],.006)
        self.assertNear(r["pair_sum_projected_area_m2"],.48)
        self.assertEqual(r["pairs_below_minimum_minus_tolerance"],0)
        r=m.compare(surface(),upper,contract())
        self.assertNear(r["minimum_witness"]["clearance_m"],-.02)

    def test_edge_point_or_disjoint_is_no_assessment(self):
        for bounds in ((1,0,2,1),(1,1,2,2),(2,0,3,1)):
            c=contract();c["roi_xz"]=[[0,0],[3,2]]
            r=m.compare(surface(),surface(*bounds,y=lambda x,z:.1),c)
            self.assertTrue(r["no_positive_area_overlap"])
            self.assertIsNone(r["minimum_witness"])
            self.assertEqual(r["positive_area_pairs"],0)

    def test_top_and_underside_not_equivalent(self):
        upper=surface(y=lambda x,z:.012)+surface(y=lambda x,z:-.003,facing="down")
        c=contract()
        self.assertNear(m.compare(surface(),upper,c)["minimum_witness"]["clearance_m"],.012)
        c["upper"]["facing"]="down"
        self.assertNear(m.compare(surface(),upper,c)["minimum_witness"]["clearance_m"],-.003)

    def test_overlap_multiple_layers_pair_sum_not_union(self):
        r=m.compare(surface(),surface(y=lambda x,z:.004)+surface(y=lambda x,z:.012),contract())
        self.assertNear(r["pair_sum_projected_area_m2"],2.)
        self.assertNear(r["minimum_witness"]["clearance_m"],.004)
        self.assertNear(r["maximum_witness"]["clearance_m"],.012)

    def test_vertical_and_nearly_degenerate_are_reported(self):
        vertical=((0,0,0),(0,1,0),(0,1,1))
        skinny=((0,0,0),(1,0,1e-13),(1,0,0))
        c=contract()
        r=m.compare(surface()+[vertical,skinny],surface(y=lambda x,z:.01),c)
        self.assertEqual(r["lower_selection"]["vertical_exact"],1)
        self.assertEqual(r["lower_selection"]["near_degenerate_excluded"],1)
        self.assertNear(r["pair_sum_projected_area_m2"],1.)
        r=m.compare([vertical],[vertical],c)
        self.assertTrue(r["no_positive_area_overlap"])

    def test_exact_tolerance_boundary_not_violation(self):
        c=contract()
        r=m.compare(surface(),surface(y=lambda x,z:.002),c)
        self.assertEqual(r["pairs_below_minimum_minus_tolerance"],0)
        self.assertGreater(r["pairs_near_minimum_only"],0)

    def test_translation_invariance(self):
        def move(ts):
            return [tuple((x+1200.,y+17.,z-900.)for x,y,z in t)for t in ts]
        c=contract();c["roi_xz"]=[[1200,-900],[1201,-899]]
        r=m.compare(move(surface()),move(surface(y=lambda x,z:.006)),c)
        self.assertNear(r["minimum_witness"]["clearance_m"],.006)
        self.assertNear(r["pair_sum_projected_area_m2"],1.)

    def test_invalid_contracts(self):
        changes=[
            lambda c:c.update(extra=True), lambda c:c.update(axes="Z-up"),
            lambda c:c.update(units="cm"), lambda c:c.update(asset_sha256="X"*64),
            lambda c:c["upper"].update(component=True), lambda c:c["upper"].update(component=-1),
            lambda c:c["upper"].update(purpose=" "), lambda c:c["upper"].update(facing="unknown"),
            lambda c:c["lower"].update(facing="down"), lambda c:c.update(upper=c["lower"]),
            lambda c:c.update(roi_xz=[[0,0],[0,1]]),
            lambda c:c.update(roi_xz=[[0,0],[10**400,1]]),
            lambda c:c.update(minimum_clearance_m=float("nan")),
            lambda c:c.update(height_tolerance_m=0), lambda c:c.update(height_tolerance_m=True)]
        for fn in changes:
            c=contract();fn(c)
            with self.subTest(c=c),self.assertRaises(ValueError):
                m.validate(c)

    def test_input_coordinate_limits(self):
        for x in (float("nan"),10**400,10001.):
            with self.assertRaises(ValueError):
                m.compare([((x,0,0),(1,0,1),(1,0,0))],surface(),contract())

    def test_pair_budget(self):
        with patch.object(m,"MAX_PAIRS",0),self.assertRaisesRegex(ValueError,"pair budget"):
            m.compare(surface(),surface(),contract())

    def test_actual_glb_and_component_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"synthetic.glb"
            p.write_bytes(make_glb([("support",surface()),("cover",surface(y=lambda x,z:.007))]))
            c=contract(hashlib.sha256(p.read_bytes()).hexdigest())
            before=p.read_bytes()
            r=m.analyze(p,c)
            self.assertNear(r["minimum_witness"]["clearance_m"],.007,places=8)
            self.assertEqual(r["available_components"],{"support":1,"cover":1})
            self.assertEqual(p.read_bytes(),before)
            with self.assertRaisesRegex(ValueError,"digest mismatch"):
                m.analyze(p,contract())
            c["upper"]["component"]=10
            with self.assertRaisesRegex(ValueError,"component index"):
                m.analyze(p,c)

    def test_same_mesh_two_components(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"synthetic.glb"
            p.write_bytes(make_glb([("assembly",surface()+surface(y=lambda x,z:.008))]))
            c=contract(hashlib.sha256(p.read_bytes()).hexdigest())
            c["lower"]["mesh"]=c["upper"]["mesh"]="assembly"
            c["upper"]["component"]=1
            r=m.analyze(p,c)
            self.assertNear(r["minimum_witness"]["clearance_m"],.008,places=8)
            self.assertEqual(r["available_components"],{"assembly":2})

    def test_reject_transform_skin_and_bad_accessors(self):
        variants=[
            lambda d:d["nodes"][1].update(translation=[0,1,0]),
            lambda d:d.update(skins=[{"joints":[0]}]),
            lambda d:d["accessors"][0].update(normalized=True),
            lambda d:d["accessors"][1].update(type="VEC2"),
            lambda d:d["accessors"][0].update(count=3*m.MAX_POSITIONS),
            lambda d:d["meshes"][1].update(name="support"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"synthetic.glb"
            for change in variants:
                p.write_bytes(make_glb([("support",surface()),("cover",surface(y=lambda x,z:.01))],change))
                c=contract(hashlib.sha256(p.read_bytes()).hexdigest())
                with self.assertRaises(ValueError):
                    m.analyze(p,c)

    def test_duplicate_keys_and_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);p=d/"a.glb"; spec=d/"contract.json"; out=d/"report.json"
            p.write_bytes(make_glb([("support",surface()),("cover",surface(y=lambda x,z:.01))]))
            spec.write_text('{"schema":"x","schema":"y"}')
            with self.assertRaisesRegex(ValueError,"duplicate"):
                m.load_contract(spec)
            raw=json.dumps(contract(hashlib.sha256(p.read_bytes()).hexdigest())).encode()
            spec.write_bytes(raw)
            self.assertEqual(m.main([str(p),str(spec),"--out",str(out)]),0)
            saved=out.read_bytes()
            self.assertEqual(json.loads(saved)["contract_raw_sha256"],hashlib.sha256(raw).hexdigest())
            self.assertEqual(m.main([str(p),str(spec),"--out",str(out)]),2)
            self.assertEqual(out.read_bytes(),saved)
            with patch.object(m,"MAX_CONTRACT",3),self.assertRaisesRegex(ValueError,"byte budget"):
                m.load_contract(spec)

    def test_reproducibility(self):
        lower=surface();upper=surface(y=lambda x,z:.001+z*.004,diagonal=True);c=contract()
        self.assertEqual(m.compare(lower,upper,c),m.compare(lower,upper,c))


if __name__ == "__main__":
    unittest.main()
