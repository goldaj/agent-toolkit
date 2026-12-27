"""Inspect named triangle meshes and optional MultiMesh instance tables without a game engine.

MIT License. Copyright (c) 2026 goldaj. See PROVENANCE.md for source and scope.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path, PureWindowsPath
import struct
import sys

HEADER = struct.Struct("<4sIII4s")
COLUMNS = (12, 16, 20)
SCHEMA = "scene-3d/1"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _mapping(data, label):
    _require(isinstance(data, dict), f"{label} must be an object")
    return data


def _text(data, label):
    _require(isinstance(data, str) and data.strip(), f"{label} must be a non-empty string")
    return data


def _array(data, label):
    _require(isinstance(data, list) and data, f"{label} must be a non-empty array")
    return data


def _integer(value, label, minimum=0):
    _require(type(value) is int and value >= minimum, f"{label} must be an integer >= {minimum}")
    return value


def _file(root, name):
    name = _text(name, "path")
    win = PureWindowsPath(name)
    _require(
        not win.anchor and ":" not in name and "\\" not in name, "Use only relative POSIX paths"
    )
    _require(
        all(part not in ("", ".", "..") for part in name.split("/")), "Unexpected path component"
    )
    path = (root / name).resolve()
    _require(
        path.is_relative_to(root) and path.is_file(), f"Missing or outside the asset root: {name}"
    )
    return path


def _glb(data):
    """Read the JSON chunk. Binary payloads are never loaded as code or expanded."""
    size = data.stat().st_size
    with data.open("rb") as stream:
        raw = stream.read(HEADER.size)
        _require(len(raw) == HEADER.size, "Truncated GLB header")
        magic, version, declared, length, kind = HEADER.unpack(raw)
        _require(
            magic == b"glTF" and version == 2 and kind == b"JSON", "Expected GLB 2, JSON first"
        )
        _require(
            declared == size and length <= size - HEADER.size and length % 4 == 0,
            "Invalid GLB size",
        )
        document = _mapping(json.loads(stream.read(length).decode("utf-8")), "glTF")
        while stream.tell() < size:
            raw = stream.read(8)
            _require(len(raw) == 8, "Truncated GLB chunk")
            length, _ = struct.unpack("<I4s", raw)
            _require(length <= size - stream.tell() and length % 4 == 0, "Invalid GLB chunk size")
            stream.seek(length, 1)
    _require(_mapping(document.get("asset"), "asset").get("version") == "2.0", "Expected glTF 2.0")
    return document


def _mesh_counts(path, required, names):
    document = _glb(path)
    accessors = _array(document.get("accessors"), "accessors")

    def accessor(index):
        _require(_integer(index, "accessor") < len(accessors), "Missing accessor")
        return _mapping(accessors[index], "accessor")

    triangles = 0
    for mesh in _array(document.get("meshes"), "meshes"):
        name = _text(_mapping(mesh, "mesh").get("name"), "mesh name")
        _require(name not in names, f"Duplicate mesh: {name}")
        names.add(name)
        for primitive in _array(mesh.get("primitives"), "primitives"):
            prim = _mapping(primitive, "primitive")
            _require(_integer(prim.get("mode", 4), "mode") == 4, f"{name}: expected TRIANGLES")
            attrs = _mapping(prim.get("attributes"), "attributes")
            missing = required.difference(attrs)
            _require(not missing, f"{name}: missing channels {sorted(missing)}")
            vertices = _integer(accessor(attrs["POSITION"]).get("count"), "vertex count", 1)
            for attr in required:
                count = _integer(accessor(attrs[attr]).get("count"), attr, 1)
                _require(count == vertices, f"{name}: inconsistent vertex count for {attr}")
            if "indices" in prim:
                index = accessor(prim["indices"])
                _require(index.get("type") == "SCALAR", f"{name}: invalid index accessor")
                count = _integer(index.get("count"), "indices", 1)
            else:
                count = vertices
            _require(count % 3 == 0, f"{name}: incomplete triangle")
            triangles += count // 3
    return triangles


def _layout(floats):
    size = _integer(floats, "floats")
    _require(size in COLUMNS, "Need a 3D transform and zero, one or two groups of four floats")
    return struct.Struct(f"<{size}f")


def transform_row(origin, basis_x, basis_y, basis_z, *channels):
    """Flatten the supplied axes as columns and interleave translation as column 4."""
    _require(
        len(channels) <= 2 and all(len(c) == 4 for c in channels),
        "Expected zero to two RGBA groups",
    )
    _require(all(len(p) == 3 for p in (origin, basis_x, basis_y, basis_z)), "Expected 3D axes")
    x, y, z, p = basis_x, basis_y, basis_z, origin
    return (
        x[0],
        y[0],
        z[0],
        p[0],
        x[1],
        y[1],
        z[1],
        p[1],
        x[2],
        y[2],
        z[2],
        p[2],
        *(v for channel in channels for v in channel),
    )


def encode_rows(values, floats=20):
    """Pack a nonempty flat sequence. Do not mutate it, even on a big-endian host."""
    from array import array

    layout = _layout(floats)
    _require(len(values) > 0 and len(values) % floats == 0, "Unexpected instance row length")
    packed = array("f", values)
    _require(packed.itemsize * floats == layout.size, "Expected IEEE-754 float32")
    _require(all(map(math.isfinite, packed)), "Non-finite instance input")
    if sys.byteorder != "little":
        packed.byteswap()
    return packed.tobytes()


def _placements(root, conf, meshes):
    obj = _mapping(conf, "instances")
    _require(
        not set(obj).difference({"index", "buffer", "prefix", "floats", "fields"}),
        "Unknown instances key",
    )
    fields = obj.get("fields", ["model", "offset", "count"])
    _require(isinstance(fields, list) and len(fields) == 3, "Expected model, offset and count keys")
    _require(len({_text(s, "field") for s in fields}) == 3, "Duplicate field")
    model, offset, count = fields
    prefix = obj.get("prefix", "")
    _require(isinstance(prefix, str), "Invalid prefix")
    layout = _layout(obj.get("floats", 20))
    table = json.loads(_file(root, obj.get("index")).read_text(encoding="utf-8"))
    data = _file(root, obj.get("buffer"))
    end = 0
    for i, record in enumerate(_array(table, "instance index")):
        row = _mapping(record, "instance record")
        name = prefix + _text(row.get(model), f"model {i}")
        _require(name in meshes, f"Unknown instance mesh: {name}")
        _require(_integer(row.get(offset), "offset") == end, f"Incorrect byte offset in record {i}")
        end += _integer(row.get(count), "count", 1) * layout.size
    _require(end == data.stat().st_size, "Instance buffer length mismatch")
    with data.open("rb") as stream:
        while chunk := stream.read(layout.size * 1024):
            _require(len(chunk) % layout.size == 0, "Truncated instance row")
            _require(
                all(math.isfinite(n) for row in layout.iter_unpack(chunk) for n in row),
                "Non-finite value",
            )
    return end // layout.size


def audit(root, profile):
    """Apply the supplied asset contract to an explicit root, returning integer totals."""
    root = Path(root).resolve()
    config = _mapping(profile, "profile")
    _require(config.get("schema") == SCHEMA, "Unsupported scene contract")
    keys = {"schema", "glb", "attributes", "godot_import", "instances"}
    _require(set(config).issubset(keys), "Unknown profile key")
    channels = _array(config.get("attributes", ["POSITION"]), "attributes")
    required = {_text(name, "attribute") for name in channels}
    _require(
        len(required) == len(channels) and "POSITION" in required,
        "Missing POSITION or duplicate channel",
    )
    imports = config.get("godot_import", False)
    _require(type(imports) is bool, "godot_import must be a boolean")
    names = set()
    triangles = 0
    for name in _array(config.get("glb"), "glb"):
        file = _file(root, name)
        if imports:
            _file(root, name + ".import")
        try:
            triangles += _mesh_counts(file, required, names)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
    total = _placements(root, config["instances"], names) if "instances" in config else 0
    return {"meshes": len(names), "triangles": triangles, "instances": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument(
        "--root", type=Path, help="Defaults to the parent directory of the contract"
    )
    args = parser.parse_args()
    try:
        config = json.loads(args.profile.read_text(encoding="utf-8"))
        print(json.dumps(audit(args.root or args.profile.parent, config), sort_keys=True))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
