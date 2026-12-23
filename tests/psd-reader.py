"""Read-only checks on synthetic UI fixtures and PSD outputs. No image editing."""

import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from PIL import __version__ as pil_version
from psd_tools import PSDImage
from psd_tools import __version__ as psd_version
from psd_tools.constants import BlendMode

if not __debug__:
    raise RuntimeError("Run without -O to enable pixel comparisons")
tests = Path(__file__).resolve().parent
skills = tests.parent / "skills"
workspace = tempfile.TemporaryDirectory()
root = Path(workspace.name)
subprocess.run(["node", tests / "icon-sheet.cjs", root], check=True)
subprocess.run(
    [
        "node",
        skills / "image-layer-extraction/scripts/extract.mjs",
        root / "source.png",
        root / "decoupe",
    ],
    check=True,
    stdout=sys.stderr,
)


def read(name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def sha(name):
    return hashlib.sha256((root / name).read_bytes()).hexdigest()


def decode(name):
    with Image.open(root / name) as image:
        assert image.mode == "RGBA"
        return np.array(image)


def compare(image, ref):
    assert image.mode == "RGBA"
    a = np.asarray(image, dtype=np.float64)
    b = np.asarray(ref, dtype=np.float64)
    assert a.shape == b.shape
    errors = np.max(np.abs(a[:, :, :3] * a[:, :, 3:] - b[:, :, :3] * b[:, :, 3:]), axis=-1) / 255
    y, x = np.unravel_index(errors.argmax(), errors.shape)
    return {
        "alpha_differences": int(np.sum(a[:, :, 3] != b[:, :, 3])),
        "premult_rgb_different": int(np.sum(errors > 0)),
        "above_1_5": int(np.sum(errors > 1.5)),
        "max_premultiplied": float(errors[y, x]),
        "worst_xy": [int(x), int(y)],
        "actual_rgba": a[y, x].astype(int).tolist(),
        "expected_rgba": b[y, x].astype(int).tolist(),
    }


spec = read("decoupe/layers.json")
names = {tuple(e["rect"]): e["name"] for e in read("expected.json")}
for entry in spec["layers"]:
    entry["name"] = names[tuple(entry["rect"])]
named = root / "decoupe/named.json"
named.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
subprocess.run(
    ["node", skills / "layered-psd-generation/scripts/build.mjs", named, root / "psd"],
    check=True,
    stdout=sys.stderr,
)
manifest = read("decoupe/named.json")
expected = {e["name"]: e for e in read("expected.json")}
report = read("psd/report.json")
src = decode("source.png")
assert manifest["sourceSha256"] == sha("source.png")
assert manifest["preview"]["sha256"] == sha("decoupe/preview.png")
assert report["manifestSha256"] == sha("decoupe/named.json")
assert report["psdSha256"] == sha("psd/document.psd")
assert report["previewSha256"] == sha("psd/preview.png")
assert report["verified"] and report["maxPremultipliedError"] <= 1.5
assert np.array_equal(src, decode("decoupe/preview.png")) and np.array_equal(
    src, decode("psd/preview.png")
)
doc = PSDImage.open(root / "psd/document.psd")
assert list(doc.size) == manifest["size"] == [480, 128]
assert len(doc) == len(expected) == len(manifest["layers"]) == 5
assert doc.depth == 8 and doc.channels == 4
out = {
    "python": platform.python_version(),
    "psd_tools": psd_version,
    "pillow": pil_version,
    "numpy": np.__version__,
    "source_sha256": manifest["sourceSha256"],
    "psd_sha256": report["psdSha256"],
    "alpha_nonzero": int(np.sum(src[:, :, 3] > 0)),
    "partial_pixels": int(np.sum((src[:, :, 3] > 0) & (src[:, :, 3] < 255))),
    "layers": [],
    "png_exact": True,
}
coverage = np.zeros(src.shape[:2], dtype=bool)
for layer_record, d in zip(doc, manifest["layers"]):
    x, y, w, h = d["rect"]
    assert layer_record.bbox == (x, y, x + w, y + h)
    assert (
        layer_record.name == d["name"]
        and layer_record.visible
        and layer_record.opacity == 255
        and layer_record.blend_mode == BlendMode.NORMAL
    )
    assert sha("decoupe/" + d["file"]) == d["sha256"]
    extracted = decode("decoupe/" + d["file"])
    layer = np.asarray(layer_record.topil(apply_icc=False))
    assert np.array_equal(layer, extracted)
    mask = layer[:, :, 3] > 0
    assert expected[layer_record.name]["rect"] == d["rect"]
    assert np.sum(mask) == d["pixels"] == expected[layer_record.name]["pixels"]
    assert np.sum(mask & (layer[:, :, 3] < 255)) == expected[layer_record.name]["partial"]
    assert np.array_equal(layer[mask], src[y : y + h, x : x + w][mask])
    assert not coverage[y : y + h, x : x + w][mask].any()
    coverage[y : y + h, x : x + w][mask] = True
    layer_record.visible = False
    hidden = doc.composite(force=True, ignore_preview=True, apply_icc=False)
    layer_record.visible = True
    hidden_reference = src.copy()
    hidden_reference[y : y + h, x : x + w][mask] = 0
    check = compare(hidden, hidden_reference)
    assert check["alpha_differences"] == 0 and check["max_premultiplied"] <= 1
    out["layers"].append(
        {
            "name": layer_record.name,
            "rect": d["rect"],
            "rgba_bytes_checked": layer.size,
            "rgba_exact": True,
            "pixels": d["pixels"],
            "hidden": check,
        }
    )
assert np.array_equal(coverage, src[:, :, 3] > 0)
out["ag_psd_max_premultiplied"] = report["maxPremultipliedError"]
out["psd_tools_merged"] = compare(doc.topil(apply_icc=False), src)
out["psd_tools_recomputed"] = compare(
    doc.composite(force=True, ignore_preview=True, apply_icc=False), src
)
raw = np.stack(
    [np.asarray(doc.topil(channel=i, apply_icc=False), float) for i in range(4)], axis=-1
)
x, y = out["psd_tools_merged"]["worst_xy"]
out["psd_tools_merged"]["raw_with_white_matte_at_worst"] = raw[y, x].astype(int).tolist()
s = src.astype(float)
expected_white = s[:, :, :3] * s[:, :, 3:] / 255 + 255 - s[:, :, 3:]
out["max_raw_white_matte_error_visible"] = float(
    np.max(np.abs(raw[coverage, :3] - expected_white[coverage]))
)
out["bytes_checked"] = sum(layer_record["rgba_bytes_checked"] for layer_record in out["layers"])
assert (
    out["psd_tools_merged"]["alpha_differences"]
    == out["psd_tools_recomputed"]["alpha_differences"]
    == 0
)
assert out["psd_tools_recomputed"]["max_premultiplied"] <= 1
print(
    json.dumps(
        {
            "psd_sha256": out["psd_sha256"],
            "reader": psd_version,
            "rgba_bytes": out["bytes_checked"],
            "exact_layers": len(doc),
            "embedded_max": out["psd_tools_merged"]["max_premultiplied"],
            "composite_max": out["psd_tools_recomputed"]["max_premultiplied"],
        }
    )
)
workspace.cleanup()
