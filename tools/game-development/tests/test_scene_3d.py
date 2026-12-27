"""Offline contract tests. Geometry is a synthetic triangle, with no external assets."""

from array import array
import copy
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "scene-3d" / "scene_assets.py"
spec = importlib.util.spec_from_file_location("scene_assets", TOOL)
scene = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scene)


def triangle(name="test"):
    return {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "buffers": [{"byteLength": 78}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": 36},
            {"buffer": 0, "byteOffset": 36, "byteLength": 36},
            {"buffer": 0, "byteOffset": 72, "byteLength": 6},
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": 3,
                "type": "VEC3",
                "min": [0, 0, 0],
                "max": [1, 1, 0],
            },
            {"bufferView": 1, "componentType": 5126, "count": 3, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5123, "count": 3, "type": "SCALAR"},
        ],
        "meshes": [
            {
                "name": name,
                "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2}],
            }
        ],
    }


def glb(document):
    raw = json.dumps(document).encode()
    raw += b" " * (-len(raw) % 4)
    binary = struct.pack("<18f3H2x", 0, 0, 0, 1, 0, 0, 0, 1, 0, *((0, 0, 1) * 3), 0, 1, 2)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(raw) + len(binary), len(raw), b"JSON")
    return header + raw + struct.pack("<I4s", len(binary), b"BIN\0") + binary


class SceneTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.mesh = self.root / "test.glb"
        self.mesh.write_bytes(glb(triangle()))
        self.profile = {
            "schema": "scene-3d/1",
            "glb": ["test.glb"],
            "attributes": ["POSITION", "NORMAL"],
        }

    def audit(self, **changes):
        return scene.audit(self.root, {**self.profile, **changes})

    def table(self, width=20):
        self.profile["instances"] = {
            "index": "index.json",
            "buffer": "s.bin",
            "floats": width,
            "fields": ["name", "start", "length"],
            "prefix": "te",
        }
        rows = [
            {"name": "st", "start": 0, "length": 1},
            {"name": "st", "start": width * 4, "length": 2},
        ]
        (self.root / "index.json").write_text(json.dumps(rows), encoding="utf-8")
        (self.root / "s.bin").write_bytes(scene.encode_rows(list(range(width * 3)), width))
        return rows

    def test_multiple_meshes_and_unindexed_triangles(self):
        other = triangle("other")
        other["meshes"][0]["primitives"][0].pop("indices")
        (self.root / "other.glb").write_bytes(glb(other))
        self.assertEqual(
            self.audit(glb=["test.glb", "other.glb"]), {"meshes": 2, "triangles": 2, "instances": 0}
        )
        with self.assertRaisesRegex(ValueError, "Duplicate mesh"):
            self.audit(glb=["test.glb", "test.glb"])

    def test_import_channel_and_schema(self):
        with self.assertRaises(ValueError):
            self.audit(godot_import=True)
        self.mesh.with_suffix(".glb.import").touch()
        self.assertEqual(self.audit(godot_import=True)["triangles"], 1)
        for config in (
            {"attributes": ["POSITION", "TEXCOORD_0"]},
            {"attributes": ["NORMAL"]},
            {"schema": "other"},
            {"glb": []},
            {"glbs": []},
            {"godot_import": 1},
        ):
            with self.subTest(config=config), self.assertRaises(ValueError):
                self.audit(**config)

    def test_bad_meshes(self):
        for i in range(6):
            doc = triangle()
            prim = doc["meshes"][0]["primitives"][0]
            if i == 0:
                prim["indices"] = -1
            if i == 1:
                prim["mode"] = 1
            if i == 2:
                doc["accessors"][1]["count"] = 2
            if i == 3:
                doc["accessors"][2]["count"] = 4
            if i == 4:
                prim["attributes"]["POSITION"] = 7
            if i == 5:
                doc["accessors"][0]["count"] = True
            self.mesh.write_bytes(glb(doc))
            with self.subTest(i=i), self.assertRaises(ValueError):
                self.audit()

    def test_header_and_chunks(self):
        good = self.mesh.read_bytes()
        for bad in (
            b"",
            b"xxxx" + good[4:],
            good[:-4],
            good[:12] + struct.pack("<I", 2) + good[16:],
            good[:-88] + struct.pack("<I", 84) + good[-84:],
        ):
            self.mesh.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.audit()

    def test_relative_paths(self):
        for path in [
            "../test.glb",
            "./test.glb",
            "/test.glb",
            r"sub\test.glb",
            "sub//test.glb",
            "x:test.glb",
        ]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.audit(glb=[path])

    def test_formats_and_roundtrip(self):
        for width in (12, 16, 20):
            self.table(width)
            self.assertEqual(self.audit()["instances"], 3)
            channels = [(1, 2, 3, 4), (5, 6, 7, 8)][: width // 4 - 3]
            row = scene.transform_row((4, 8, 12), (1, 5, 9), (2, 6, 10), (3, 7, 11), *channels)
            expected = tuple(range(1, 13)) + tuple(range(1, width - 11))
            self.assertEqual(row, expected)
            data = array("f", row)
            self.assertEqual(scene.encode_rows(data, width), struct.pack(f"<{width}f", *expected))
            self.assertEqual(list(data), list(row))

    def test_corrupt_rows(self):
        rows = self.table()
        for patch in (
            {"name": "other"},
            {"start": 1},
            {"length": -2},
            {"length": False},
            {"length": 4},
        ):
            changed = copy.deepcopy(rows)
            changed[1].update(patch)
            (self.root / "index.json").write_text(json.dumps(changed), encoding="utf-8")
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                self.audit()
        self.table()
        (self.root / "s.bin").write_bytes(struct.pack("<60f", float("inf"), *([1] * 59)))
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            self.audit()

    def test_reject_invalid_encoder(self):
        for data, width in (([1] * 20, 12), ([1] * 21, 21), ([], 20), ([float("nan")] * 20, 20)):
            with self.assertRaises(ValueError):
                scene.encode_rows(data, width)
        with self.assertRaises(ValueError):
            scene.transform_row(*[(1, 2, 3)] * 5)

    def test_cli(self):
        self.table()
        spec_path = self.root / "profile.json"
        spec_path.write_text(json.dumps(self.profile), encoding="utf-8")
        cmd = [sys.executable, "-B", str(TOOL), str(spec_path)]
        run = subprocess.run(cmd, capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), self.audit())
        self.mesh.unlink()
        error = subprocess.run(cmd, capture_output=True)
        self.assertEqual(error.returncode, 2)
        self.assertNotIn(b"Traceback", error.stderr)


if __name__ == "__main__":
    unittest.main()
