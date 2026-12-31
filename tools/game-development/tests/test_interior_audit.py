"""Offline synthetic fixtures for interior evidence and mesh identity."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scene-3d"))
from interior_audit import GLB, audit, compare_shapes
import interior_audit

TOOL = Path(interior_audit.__file__)
TRIANGLE = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]
QUAD = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)]


def glb(positions, indices, name, color=0):
    binary = b"".join(struct.pack("<3f", *p) for p in positions)
    offset = len(binary)
    if indices is not None:
        binary += struct.pack("<%dH" % len(indices), *indices)
    d = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(binary)}],
         "bufferViews": [{"buffer": 0, "byteLength": offset}],
         "accessors": [{"bufferView": 0, "type": "VEC3", "componentType": 5126, "count": len(positions)}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [color, 0, 0, 1]}}],
         "meshes": [{"name": name, "primitives": [{"attributes": {"POSITION": 0}, "material": 0}]}]}
    if indices is not None:
        d["bufferViews"].append({"buffer": 0, "byteOffset": offset, "byteLength": 2 * len(indices)})
        d["accessors"].append({"bufferView": 1, "type": "SCALAR", "componentType": 5123, "count": len(indices)})
        d["meshes"][0]["primitives"][0]["indices"] = 1
    raw = json.dumps(d).encode()
    raw += b" " * (-len(raw) % 4)
    binary += b"\0" * (-len(binary) % 4)
    return (struct.pack("<4sIIII", b"glTF", 2, 28 + len(raw) + len(binary), len(raw), 0x4E4F534A)
            + raw + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def png(color):
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B",2, 2, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes([0, color, 0, 0, color, 0, 0]) * 2)) + chunk(b"IEND", b""))


class InteriorAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("a.glb", glb(TRIANGLE, [0, 1, 2], "chair"))
        self.write("b.glb", glb(QUAD, [0, 1, 2, 2, 1, 3], "shelf"))
        self.manifest = {
            "schema": "interior-audit/1", "engine": "Synthetic 1, demo profile", "revision": "fixture",
            "required_checks": ["walk", "art-review"], "required_views": ["entry", "reverse"],
            "max_primary_overlap": 0.6, "min_primary_shapes": 1,
            "interiors": [self.room("a", "chair", 1), self.room("b", "shelf", 3)]
        }

    def write(self, name, data):
        (self.root / name).write_bytes(data)
        return sha256(data).hexdigest()

    def room(self, key, mesh, n):
        views = []
        checks = []
        for i, role in enumerate(("entry", "reverse")):
            p = key + role + ".png"
            views.append({"role": role, "path": p, "sha256": self.write(p, png(n + i))})
        for check in ("walk", "art-review"):
            p = key + check + ".txt"
            checks.append({"name": check, "status": "pass", "notes": "Synthetic evidence only",
                           "path": p, "sha256": self.write(p, f"{key} {check}\n".encode())})
        return {"id": key, "map_id": f"map-{key}", "door_id": f"door-{key}", "use": "room",
                "layout": "example-" + key, "palette": ["brown", "white"], "atmosphere": "quiet",
                "provenance": "synthetic fixture",
                "furniture": [{"asset": key + ".glb", "mesh": mesh, "role": "primary"}],
                "asset_sha256": {key + ".glb": sha256((self.root/(key+".glb")).read_bytes()).hexdigest()},
                "views": views, "checks": checks}

    def run_audit(self, manifest=None):
        return audit(self.root, self.root, manifest or self.manifest)

    def test_valid(self):
        r = self.run_audit()
        self.assertTrue(r["ok"], r["issues"])
        self.assertEqual(r["pairwise"], [])
        self.assertEqual(r["disjoint_pairs"], 1)
        self.assertEqual(r["interiors"]["a"]["primary"][0]["triangles"], 1)
        self.assertEqual(r["interiors"]["a"]["views"][0]["dimensions"], [2, 2])

    def test_recolored_renamed_scaled_and_reordered_detected(self):
        p = [(3+2*x, 5+2*y, 8+2*z) for x, y, z in reversed(TRIANGLE)]
        self.manifest["interiors"][1]["asset_sha256"]["b.glb"] = self.write("b.glb", glb(p, [1, 0, 2], "shelf", 0.7))
        r = self.run_audit()
        self.assertFalse(r["ok"])
        self.assertEqual(r["pairwise"][0]["primary_jaccard"], 1)
        self.assertNotEqual(r["interiors"]["a"]["asset_sha256"]["a.glb"],
                            r["interiors"]["b"]["asset_sha256"]["b.glb"])
        self.assertEqual(r["interiors"]["a"]["primary"][0]["shape_sha256"],
                         r["interiors"]["b"]["primary"][0]["shape_sha256"])

    def test_nonindexed_and_invalid_indices(self):
        self.manifest["interiors"][1]["asset_sha256"]["b.glb"] = self.write("b.glb", glb(TRIANGLE, None, "shelf"))
        self.assertFalse(self.run_audit()["ok"])
        self.write("b.glb", glb(TRIANGLE, [0, 1, 3], "shelf"))
        with self.assertRaisesRegex(ValueError, "invalid triangle indices"):
            self.run_audit()

    def test_shape_uses_triangles_not_just_dimensions(self):
        self.manifest["interiors"][1]["asset_sha256"]["b.glb"] = self.write("b.glb", glb([(0,0,0),(1,0,0),(1,1,0)], [0,1,2], "shelf"))
        self.assertTrue(self.run_audit()["ok"])
        self.assertEqual(GLB(self.root/"a.glb").shape("chair")["local_dimensions"],
                         GLB(self.root/"b.glb").shape("shelf")["local_dimensions"])

    def test_distinct_primary_shapes_and_shared_allowance(self):
        self.manifest["min_primary_shapes"] = 2
        self.manifest["interiors"][0]["furniture"].append({"asset":"b.glb","mesh":"shelf","role":"shared"})
        self.manifest["interiors"][0]["asset_sha256"]["b.glb"] = sha256((self.root/"b.glb").read_bytes()).hexdigest()
        r = self.run_audit()
        self.assertFalse(r["ok"])
        self.assertEqual(len([s for s in r["issues"] if "distinct primary" in s]), 2)

    def test_map_door_and_evidence_sha(self):
        for field in ("map_id", "door_id", "id"):
            m = deepcopy(self.manifest)
            m["interiors"][1][field] = m["interiors"][0][field]
            with self.assertRaisesRegex(ValueError, "repeated"):
                self.run_audit(m)
        self.write("aentry.png", png(50))
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.run_audit()

    def test_failed_or_reused_evidence_and_capture(self):
        a,b = self.manifest["interiors"]
        a["checks"][0]["status"] = "not_run"
        b["views"][0].update({k: a["views"][0][k] for k in ("path","sha256")})
        r = self.run_audit()
        self.assertFalse(r["ok"])
        self.assertTrue(any("not_run" in s for s in r["issues"]))
        self.assertTrue(any("identical screenshot" in s for s in r["issues"]))

    def test_large_disjoint_collection_has_no_pair_rows(self):
        n = 19745
        sets = {f"room{i:05d}": {f"mesh{i:05d}-1", f"mesh{i:05d}-2"} for i in range(n)}
        result = compare_shapes(sets, 0.6)
        self.assertEqual(result["pairs_total"], n * (n - 1) // 2)
        self.assertEqual(result["disjoint_pairs"], result["pairs_total"])
        self.assertEqual(result["pairwise"], [])
        self.assertEqual(result["violating_pairs"], 0)

    def test_sparse_overlap_counts_and_bounded_detail(self):
        sets = {"a": {"x", "y"}, "b": {"x", "y"}, "c": {"y"}, "d": {"z"}}
        result = compare_shapes(sets, 0.4, max_reported_pairs=1)
        self.assertEqual(result["pairs_total"], 6)
        self.assertEqual(result["pairs_with_overlap"], 3)
        self.assertEqual(result["violating_pairs"], 3)
        self.assertEqual(result["disjoint_pairs"], 3)
        self.assertTrue(result["pairwise_truncated"])
        self.assertTrue(result["violation_samples_truncated"])
        self.assertEqual(result["max_primary_overlap_observed"], 1.0)
        self.assertEqual(len(result["pairwise"]), 1)
        self.assertEqual(len(result["violation_samples"]), 1)
        self.assertEqual(compare_shapes(sets, 0.5)["violating_pairs"], 1)

    def test_stale_asset_sha_and_duplicate_check(self):
        m = deepcopy(self.manifest)
        m["interiors"][0]["asset_sha256"]["a.glb"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "asset SHA-256 mismatch"):
            self.run_audit(m)
        m = deepcopy(self.manifest)
        check = m["interiors"][0]["checks"][0]
        check["status"] = "fail"
        m["interiors"][0]["checks"].append(deepcopy(check))
        with self.assertRaisesRegex(ValueError, "duplicate check"):
            self.run_audit(m)

    def test_missing_measures_and_cli(self):
        p = self.root / "manifest.json"
        p.write_text(json.dumps(self.manifest), encoding="utf-8")
        cmd = [sys.executable, "-B", str(TOOL), str(p),
               "--asset-root", str(self.root), "--evidence-root", str(self.root)]
        r = subprocess.run(cmd, capture_output=True)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(json.loads(r.stdout)["ok"])
        del self.manifest["interiors"][0]["views"][0]
        p.write_text(json.dumps(self.manifest), encoding="utf-8")
        r = subprocess.run(cmd, capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(json.loads(r.stdout)["ok"])
        self.manifest["interiors"][0]["furniture"][0]["asset"] = "../a.glb"
        p.write_text(json.dumps(self.manifest), encoding="utf-8")
        r = subprocess.run(cmd, capture_output=True)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(b"Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
