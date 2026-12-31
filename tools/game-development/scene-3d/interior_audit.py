"""Audit reproducible evidence and distinct primary furniture meshes in a scene collection.

MIT License. Copyright (c) 2026 goldaj. No engine execution or artistic scoring.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from bisect import bisect_right
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import struct
from functools import lru_cache

from scene_assets import _array, _file, _glb, _integer, _mapping, _require, _text

SCHEMA = "interior-audit/1"
QUANTUM = 100_000  # dimensionless, after translating and uniformly scaling to a unit extent


def digest(path):
    h = sha256()
    with Path(path).open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


class GLB:
    """Decode only embedded, static, uncompressed triangle POSITION and index accessors."""

    def __init__(self, path):
        self.document = _glb(path)
        # GLB binary chunk retrieval uses the validated offsets from _glb.
        with path.open("rb") as stream:
            stream.seek(12)
            length, _ = struct.unpack("<I4s", stream.read(8))
            stream.seek(length, 1)
            raw = stream.read(8)
            _require(len(raw) == 8, "Missing BIN chunk")
            length, kind = struct.unpack("<I4s", raw)
            _require(kind == b"BIN\0", "Expected embedded BIN immediately after JSON")
            self.binary = stream.read(length)
        buffers = _array(self.document.get("buffers"), "buffers")
        _require(len(buffers) == 1 and "uri" not in buffers[0], "External buffers unsupported")
        self.length = _integer(buffers[0].get("byteLength"), "buffer length", 1)
        _require(self.length <= len(self.binary) <= self.length + 3, "Invalid binary length")
        self.meshes = {}
        for mesh in _array(self.document.get("meshes"), "meshes"):
            name = _text(_mapping(mesh, "mesh").get("name"), "mesh name")
            _require(name not in self.meshes, f"Duplicate mesh: {name}")
            self.meshes[name] = mesh

    def accessor(self, index, positions):
        accessors = _array(self.document.get("accessors"), "accessors")
        views = _array(self.document.get("bufferViews"), "bufferViews")
        _require(_integer(index, "accessor") < len(accessors), "Missing accessor")
        a = _mapping(accessors[index], "accessor")
        _require("sparse" not in a and not a.get("normalized"), "Sparse/normalized accessor unsupported")
        vi = _integer(a.get("bufferView"), "bufferView")
        _require(vi < len(views), "Missing bufferView")
        v = _mapping(views[vi], "bufferView")
        _require(v.get("buffer") == 0 and not v.get("extensions"), "External/compressed view unsupported")
        if positions:
            _require(a.get("componentType") == 5126 and a.get("type") == "VEC3", "Expected float32 VEC3 positions")
            f = struct.Struct("<3f")
        else:
            codes = {5121: "B", 5123: "H", 5125: "I"}
            c = a.get("componentType")
            _require(a.get("type") == "SCALAR" and c in codes, "Unsupported index type")
            f = struct.Struct("<" + codes[c])
        start = _integer(v.get("byteOffset", 0), "buffer offset")
        length = _integer(v.get("byteLength"), "bufferView length", 1)
        offset = _integer(a.get("byteOffset", 0), "accessor offset")
        stride = _integer(v.get("byteStride", f.size), "stride", f.size)
        count = _integer(a.get("count"), "count", 1)
        _require(start + length <= self.length and offset + (count - 1) * stride + f.size <= length,
                 "Accessor outside its bufferView")
        return [f.unpack_from(self.binary, start + offset + i * stride) for i in range(count)]

    def shape(self, name):
        _require(name in self.meshes, f"Unknown mesh: {name}")
        triangles = []
        for p in _array(self.meshes[name].get("primitives"), "primitives"):
            _require(p.get("mode", 4) == 4 and not p.get("extensions") and not p.get("targets"),
                     f"{name}: only static uncompressed triangles supported")
            attrs = _mapping(p.get("attributes"), "attributes")
            pos = self.accessor(attrs.get("POSITION"), True)
            _require(all(math.isfinite(x) for vertex in pos for x in vertex), f"{name}: non-finite position")
            ids = [row[0] for row in self.accessor(p["indices"], False)] if "indices" in p else range(len(pos))
            _require(len(ids) % 3 == 0 and all(i < len(pos) for i in ids), f"{name}: invalid triangle indices")
            triangles.extend(tuple(pos[i] for i in ids[k:k + 3]) for k in range(0, len(ids), 3))
        _require(triangles, f"{name}: empty triangle mesh")
        vertices = [v for t in triangles for v in t]
        lower = tuple(min(v[i] for v in vertices) for i in range(3))
        upper = tuple(max(v[i] for v in vertices) for i in range(3))
        dimensions = tuple(b - a for a, b in zip(lower, upper))
        scale = max(dimensions)
        _require(scale > 0 and math.isfinite(scale), f"{name}: degenerate extent")

        def normalized(vertex):
            return tuple(round((x - a) * QUANTUM / scale) for x, a in zip(vertex, lower))

        # Canonical triangle multiset: insensitive to names, material, vertex/triangle order,
        # winding, translations and uniform scale. Rotation/retriangulation are not normalized.
        canonical = sorted(tuple(sorted(normalized(v) for v in t)) for t in triangles)
        h = sha256()
        for triangle in canonical:
            for vertex in triangle:
                h.update(struct.pack("<3i", *vertex))
        return {"shape_sha256": h.hexdigest(), "triangles": len(triangles),
                "local_dimensions": [round(x, 8) for x in dimensions]}


def _strlist(values, label, minimum=1):
    values = [_text(v, label) for v in _array(values, label)]
    _require(len(set(values)) == len(values) and len(values) >= minimum, f"Duplicate or insufficient {label}")
    return values


def _evidence(path, declared_hash):
    _require(digest(path) == _text(declared_hash, "SHA-256").lower(), f"Evidence SHA-256 mismatch: {path.name}")


def _png_size(path):
    """Check PNG signature/IHDR size, not pixels or visual quality."""
    with path.open("rb") as stream:
        raw = stream.read(24)
    _require(len(raw) == 24 and raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[8:16] == b"\x00\x00\x00\rIHDR",
             f"Expected PNG screenshot: {path.name}")
    width, height = struct.unpack(">2I", raw[16:24])
    _require(width > 0 and height > 0, "Invalid screenshot dimensions")
    return [width, height]


def compare_shapes(shape_sets, threshold, max_reported_pairs=1000):
    """Compare only pairs sharing a primary signature, using bounded report memory.

    Counts are exact; only detail rows are capped. There is no iteration over
    the disjoint pairs, which dominate collections with original furniture.
    Worst-case cost remains quadratic when nearly every interior shares a shape.
    """
    ids = sorted(shape_sets)
    inverted = defaultdict(list)
    for key in ids:
        for shape in shape_sets[key]:
            inverted[shape].append(key)
    pair_count = violation_count = 0
    maximum = 0.0
    rows, violation_samples = [], []
    for a in ids:
        shared = Counter()
        for signature in shape_sets[a]:
            keys = inverted[signature]
            start = bisect_right(keys, a)
            shared.update(keys[start:])
        for b, common in sorted(shared.items()):
            # All comparisons here have at least one shared primary shape.
            score = common / (len(shape_sets[a]) + len(shape_sets[b]) - common)
            pair_count += 1
            maximum = max(maximum, score)
            row = {"a": a, "b": b, "primary_jaccard": round(score, 6), "shared_primary_shapes": common}
            if len(rows) < max_reported_pairs:
                rows.append(row)
            if score > threshold:
                violation_count += 1
                if len(violation_samples) < max_reported_pairs:
                    violation_samples.append(row)
    total = len(ids) * (len(ids) - 1) // 2
    return {"pairs_total": total, "pairs_with_overlap": pair_count,
            "disjoint_pairs": total - pair_count, "violating_pairs": violation_count,
            "max_primary_overlap_observed": round(maximum, 6), "pairwise": rows,
            "pairwise_truncated": len(rows) < pair_count, "violation_samples": violation_samples,
            "violation_samples_truncated": len(violation_samples) < violation_count}


def audit(asset_root, evidence_root, manifest):
    asset_root, evidence_root = Path(asset_root).resolve(), Path(evidence_root).resolve()
    contract = _mapping(manifest, "manifest")
    _require(contract.get("schema") == SCHEMA, "Unsupported interior contract")
    checks = _strlist(contract.get("required_checks"), "required checks")
    views = _strlist(contract.get("required_views"), "required views", 2)
    threshold = contract.get("max_primary_overlap")
    _require(type(threshold) in (float, int) and 0 <= threshold < 1, "Primary overlap threshold must be in [0,1)")
    engine = _text(contract.get("engine"), "engine version/profile")
    revision = _text(contract.get("revision"), "tested scene revision")
    minimum = _integer(contract.get("min_primary_shapes", 2), "min_primary_shapes", 1)
    max_pairs = _integer(contract.get("max_reported_pairs", 1000), "max_reported_pairs", 1)
    results, issues = {}, []
    seen_maps, seen_doors, seen_capture_hashes = set(), set(), set()
    shape_sets = {}

    @lru_cache(maxsize=1)
    def model(path):
        return GLB(path)

    for entry in _array(contract.get("interiors"), "interiors"):
        item = _mapping(entry, "interior")
        key = _text(item.get("id"), "interior id")
        map_id = _text(item.get("map_id"), "map id")
        door_id = _text(item.get("door_id"), "door id")
        _require(key not in results and map_id not in seen_maps and door_id not in seen_doors,
                 f"{key}: repeated interior/map/door id")
        seen_maps.add(map_id)
        seen_doors.add(door_id)
        metadata = {k: _text(item.get(k), k) for k in ("use", "layout", "atmosphere", "provenance")}
        metadata["palette"] = _strlist(item.get("palette"), "palette", 2)
        primary, shared, pairs, assets = [], [], set(), {}
        for declaration in _array(item.get("furniture"), "furniture"):
            declaration = _mapping(declaration, "furniture declaration")
            path_name = _text(declaration.get("asset"), "asset")
            mesh_name = _text(declaration.get("mesh"), "mesh")
            _require((path_name, mesh_name) not in pairs, f"{key}: duplicate furniture declaration")
            pairs.add((path_name, mesh_name))
            role = declaration.get("role")
            _require(role in ("primary", "shared"), f"{key}: furniture role must be primary/shared")
            path = _file(asset_root, path_name)
            assets.setdefault(path_name, digest(path) if path_name not in assets else assets[path_name])
            result = {"asset": path_name, "mesh": mesh_name, **model(path).shape(mesh_name)}
            (primary if role == "primary" else shared).append(result)
        declared_assets = _mapping(item.get("asset_sha256"), "asset_sha256")
        _require(assets == declared_assets, f"{key}: asset SHA-256 mismatch")
        shapes = {p["shape_sha256"] for p in primary}
        shape_sets[key] = shapes
        if len(shapes) < minimum:
            issues.append(f"{key}: only {len(shapes)} distinct primary shapes, minimum {minimum}")
        captures, capture_roles = [], set()
        for capture in _array(item.get("views"), "views"):
            capture = _mapping(capture, "view")
            role = _text(capture.get("role"), "view role")
            _require(role not in capture_roles, f"{key}: duplicate view role {role}")
            capture_roles.add(role)
            path_name = _text(capture.get("path"), "capture path")
            path = _file(evidence_root, path_name)
            _evidence(path, capture.get("sha256"))
            sha = digest(path)
            if sha in seen_capture_hashes:
                issues.append(f"{key}: identical screenshot already declared")
            seen_capture_hashes.add(sha)
            captures.append({"role": role, "sha256": sha, "dimensions": _png_size(path)})
        for missing in sorted(set(views) - capture_roles):
            issues.append(f"{key}: missing view {missing}")
        passed, declared_checks = set(), set()
        for check in _array(item.get("checks"), "checks"):
            check = _mapping(check, "check")
            name = _text(check.get("name"), "check name")
            _require(name not in declared_checks, f"{key}: duplicate check {name}")
            declared_checks.add(name)
            status = check.get("status")
            _require(status in ("pass", "fail", "not_run"), f"{key}: invalid check status")
            _text(check.get("notes"), "check notes")
            if status != "pass":
                issues.append(f"{key}: {name} is {status}")
                continue
            path = _file(evidence_root, check.get("path"))
            _evidence(path, check.get("sha256"))
            passed.add(name)
        for missing in sorted(set(checks) - passed):
            issues.append(f"{key}: required check not passed: {missing}")
        results[key] = {"map_id": map_id, "door_id": door_id, "identity": metadata,
                        "asset_sha256": assets, "primary": primary, "shared": shared,
                        "views": captures, "passed_checks": sorted(passed)}

    compared = compare_shapes(shape_sets, threshold, max_pairs)
    if compared["violating_pairs"]:
        issues.append(f"{compared['violating_pairs']} primary shape pairs exceed overlap {threshold:.3f}; see violation_samples")
    return {"schema": SCHEMA, "engine": engine, "revision": revision, "ok": not issues, "issues": issues,
            "interiors": results, **compared}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--asset-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = audit(args.asset_root, args.evidence_root, manifest)
    except (OSError, ValueError, OverflowError, TypeError, KeyError, struct.error) as error:
        parser.error(str(error))
    print(json.dumps(report, sort_keys=True))
    raise SystemExit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
