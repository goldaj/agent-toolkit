"""Advisory projected clearance of two explicit local GLB triangle surfaces.

MIT License. Copyright (c) 2026 goldaj.
Analytic extrema on positive-area projected overlaps, not collision/physics or art approval.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import re
import struct
from pathlib import Path
from interior_audit import GLB, digest
from mesh_intersections import Tree, components, decoded

SCHEMA = "mesh-projected-clearance/1"
MAX_GLB = 512 * 1024 * 1024
MAX_CONTRACT = 1024 * 1024
MAX_TRIANGLES = 400_000
MAX_POSITIONS = 1_200_000
MAX_PAIRS = 2_000_000
MAX_COORD = 10_000.0
WELD = 1e-5
AREA_EPS = 1e-12
RELATIVE_AREA_EPS = 1e-10


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, limit=MAX_COORD):
    if type(value) not in (int, float):
        return False
    try:
        return abs(value) <= limit and math.isfinite(value)
    except OverflowError:
        return False


def strict(obj, keys, label):
    require(type(obj) is dict and set(obj) == set(keys), f"invalid {label} fields")


def validate(contract):
    strict(contract, ("schema", "asset_sha256", "axes", "units", "lower", "upper",
                      "roi_xz", "minimum_clearance_m", "height_tolerance_m"), "contract")
    require(contract["schema"] == SCHEMA, "unsupported schema")
    h = contract["asset_sha256"]
    require(type(h) is str and re.fullmatch(r"[a-f0-9]{64}", h), "asset SHA256 required")
    require(contract["axes"] == "Y-up/XZ" and contract["units"] == "m",
            "explicit Y-up/XZ axes and metres required")
    for role in ("lower", "upper"):
        surf = contract[role]
        strict(surf, ("mesh", "component", "facing", "purpose"), role)
        require(type(surf["mesh"]) is str and 0 < len(surf["mesh"]) <= 200,
                "invalid mesh name")
        require(type(surf["component"]) is int and 0 <= surf["component"] < MAX_TRIANGLES,
                "invalid component index")
        require(surf["facing"] in ("up", "down"), "facing must be up or down")
        require(type(surf["purpose"]) is str and 0 < len(surf["purpose"].strip()) <= 500,
                "explicit surface purpose required")
    lower, upper = contract["lower"], contract["upper"]
    require((lower["mesh"], lower["component"], lower["facing"]) !=
            (upper["mesh"], upper["component"], upper["facing"]), "identical selected surface")
    # lower must be the support's outward upper face. upper may be the visible top
    # (visually hidden by support if negative), or the lower face (physical overlap advisory).
    require(lower["facing"] == "up", "lower support must select upward facing surface")
    roi = contract["roi_xz"]
    require(type(roi) is list and len(roi) == 2 and
            all(type(p) is list and len(p) == 2 and all(number(x) for x in p) for p in roi),
            "ROI must be finite [[minX,minZ],[maxX,maxZ]]")
    require(all(b - a >= 1e-6 for a, b in zip(*roi)), "reversed or tiny ROI")
    c, t = contract["minimum_clearance_m"], contract["height_tolerance_m"]
    require(number(c, 100.) and number(t, .01) and 1e-9 <= t <= .01,
            "invalid clearance or numerical tolerance")
    return contract


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def area(poly):
    # Local differences avoid the global-coordinate shoelace cancellation near small patches.
    return .5 * abs(math.fsum(orient(poly[0], poly[i], poly[i + 1])
                             for i in range(1, len(poly) - 1))) if len(poly) >= 3 else 0.


def clip_scalar(subject, signed):
    """Clip a convex polygon by an affine nonnegative half-plane."""
    out = []
    if not subject:
        return out
    for u, v in zip(subject, subject[1:] + subject[:1]):
        su, sv = signed(u), signed(v)
        if su >= 0:
            out.append(u)
        if (su < 0) != (sv < 0):
            t = su / (su - sv)
            out.append((u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])))
    return out


def clip(subject, polygon):
    """Clip by a CCW convex polygon. Boundary-only intersections return area zero."""
    out = list(subject)
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        out = clip_scalar(out, lambda p: orient(a, b, p))
        if not out:
            break
    return out


def projected_box(poly):
    return ((min(p[0] for p in poly), 0., min(p[1] for p in poly)),
            (max(p[0] for p in poly), 0., max(p[1] for p in poly)))


def prepare(triangles, facing, roi_poly):
    """Return CCW projected triangles and ROI-clipped polygons, plus explicit omissions."""
    rows = []
    stats = dict(component_triangles=len(triangles), facing_selected=0, opposite_facing=0,
                 vertical_exact=0, near_degenerate_excluded=0, outside_or_small_roi=0,
                 participating_triangles=0)
    for i, t in enumerate(triangles):
        require(len(t) == 3 and all(len(v) == 3 and all(number(x) for x in v) for v in t),
                "invalid or out-of-domain coordinates")
        p = [(v[0], v[2]) for v in t]
        a = orient(*p)
        if a == 0:
            stats["vertical_exact"] += 1
            continue
        # cross product normal.y = -orient(XZ)
        if (a < 0) != (facing == "up"):
            stats["opposite_facing"] += 1
            continue
        stats["facing_selected"] += 1
        span2 = max((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2
                    for u, v in zip(p, p[1:] + p[:1]))
        if abs(a) <= max(2 * AREA_EPS, RELATIVE_AREA_EPS * span2):
            stats["near_degenerate_excluded"] += 1
            continue
        if a < 0:
            p.reverse()
            t = tuple(reversed(t))
            a = -a
        cut = clip(p, roi_poly)
        if area(cut) <= AREA_EPS:
            stats["outside_or_small_roi"] += 1
            continue
        rows.append((projected_box(cut), (i, p, t, a, cut)))
    stats["participating_triangles"] = len(rows)
    return rows, stats


def height(row, point):
    _, p, t, a, _ = row
    u = orient(p[0], point, p[2]) / a
    v = orient(p[0], p[1], point) / a
    y = t[0][1] + u * (t[1][1] - t[0][1]) + v * (t[2][1] - t[0][1])
    require(math.isfinite(y) and abs(y) <= MAX_COORD + 1., "unstable height interpolation")
    return y


def compare(lower, upper, contract):
    """Pure triangle-soup core. Callers explicitly select component and face direction."""
    validate(contract)
    require(len(lower) + len(upper) <= MAX_TRIANGLES, "triangle work budget exceeded")
    (x0, z0), (x1, z1) = contract["roi_xz"]
    roi_poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    lo, lo_stats = prepare(lower, contract["lower"]["facing"], roi_poly)
    hi, hi_stats = prepare(upper, contract["upper"]["facing"], roi_poly)
    threshold, eps = contract["minimum_clearance_m"], contract["height_tolerance_m"]
    tree = Tree(hi) if hi else None
    tested = positive = boundary = low = near = penetrations = 0
    areas = []
    low_areas = []
    penetration_areas = []
    worst = None
    worst_max = None
    for bb, a in lo:
        if tree is None:
            break
        for b in tree.candidates(bb):
            tested += 1
            require(tested <= MAX_PAIRS, "projected candidate pair budget exceeded")
            p = clip(a[-1], b[-1])
            ar = area(p)
            if ar <= AREA_EPS:
                boundary += 1
                continue
            positive += 1
            # The signed height difference is affine on this convex intersected patch.
            # Its extrema are therefore at the vertices, including intersections of
            # source triangle edges and ROI clipping edges, not only input vertices.
            def gap(k):
                return height(b, k) - height(a, k)
            values = [(gap(k), k) for k in p]
            mn, pt = min(values)
            mx, pmax = max(values)
            witness = (mn, pt, a[0], b[0], height(a, pt), height(b, pt))
            extreme = (mx, pmax, a[0], b[0], height(a, pmax), height(b, pmax))
            if worst is None or witness < worst:
                worst = witness
            if worst_max is None or extreme[0] > worst_max[0] or (
                    extreme[0] == worst_max[0] and extreme[1:] < worst_max[1:]):
                worst_max = extreme
            areas.append(ar)
            if mn < threshold - eps:
                low += 1
                low_areas.append(area(clip_scalar(p, lambda k: threshold - eps - gap(k))))
            elif mn <= threshold + eps:
                near += 1
            if mn < -eps:
                penetrations += 1
                penetration_areas.append(area(clip_scalar(p, lambda k: -eps - gap(k))))

    def as_witness(w):
        if w is None:
            return None
        return dict(clearance_m=w[0], xz=list(w[1]), lower_component_triangle=w[2],
                    upper_component_triangle=w[3], lower_y_m=w[4], upper_y_m=w[5])

    return {
        "lower_selection": lo_stats, "upper_selection": hi_stats,
        "projected_candidate_pairs": tested, "positive_area_pairs": positive,
        "boundary_or_small_pairs": boundary, "pairs_below_minimum_minus_tolerance": low,
        "pairs_near_minimum_only": near, "pairs_negative_beyond_tolerance": penetrations,
        "pair_sum_projected_area_m2": math.fsum(areas),
        "pair_sum_below_minimum_minus_tolerance_area_m2": math.fsum(low_areas),
        "pair_sum_negative_beyond_tolerance_area_m2": math.fsum(penetration_areas),
        "minimum_witness": as_witness(worst), "maximum_witness": as_witness(worst_max),
        "no_positive_area_overlap": positive == 0,
        "omissions": {"projected_area_epsilon_m2": AREA_EPS,
                      "relative_projected_double_area_epsilon": RELATIVE_AREA_EPS},
    }


def declared(g, name):
    """Predecode budget on selected static mesh declarations; parser is not a security sandbox."""
    require(isinstance(g.meshes, dict) and name in g.meshes, "unknown mesh")
    tris = npos = 0
    accs = g.document["accessors"]
    for primitive in g.meshes[name]["primitives"]:
        require(primitive.get("mode", 4) == 4 and not primitive.get("extensions") and
                not primitive.get("targets"), "unsupported primitive")
        pos = primitive["attributes"]["POSITION"]
        require(type(pos) is int and 0 <= pos < len(accs), "invalid POSITION accessor")
        a = accs[pos]
        count = a["count"]
        require(type(count) is int and count > 0 and a["type"] == "VEC3" and
                a["componentType"] == 5126 and a.get("normalized", False) is False,
                "POSITION must be nonnormalized float VEC3")
        npos += count
        if "indices" in primitive:
            ix = primitive["indices"]
            require(type(ix) is int and 0 <= ix < len(accs), "bad index accessor")
            a = accs[ix]
            require(a.get("type") == "SCALAR" and a.get("componentType") in (5121, 5123, 5125)
                    and a.get("normalized", False) is False, "invalid index declaration")
            count = a["count"]
        require(type(count) is int and count > 0 and count % 3 == 0, "invalid triangle count")
        tris += count // 3
        require(tris <= MAX_TRIANGLES and npos <= MAX_POSITIONS, "selected geometry budget exceeded")
    return tris, npos


def analyze(glb, contract):
    validate(contract)
    p = Path(glb)
    require(p.stat().st_size <= MAX_GLB, "GLB byte budget exceeded")
    h = digest(p)
    require(h == contract["asset_sha256"], "GLB digest mismatch")
    g = GLB(p)
    require(not any(g.document.get(k) for k in ("skins", "animations", "extensions",
                                               "extensionsUsed", "extensionsRequired")),
            "unsupported animated, skinned or extended GLB")
    names = {contract["lower"]["mesh"], contract["upper"]["mesh"]}
    require(all(sum(m.get("name") == name for m in g.document["meshes"]) == 1 for name in names),
            "mesh names must be unique")
    counts = {name: declared(g, name) for name in names}
    require(sum(v[0] for v in counts.values()) <= MAX_TRIANGLES and
            sum(v[1] for v in counts.values()) <= MAX_POSITIONS, "cumulative geometry budget exceeded")
    groups = {}
    for name in sorted(names):
        triangles = decoded(g, name)
        require(len(triangles) == counts[name][0], "decoded triangle count mismatch")
        require(all(len(t) == 3 and all(len(v) == 3 and all(number(q) for q in v) for v in t)
                    for t in triangles), "invalid or out-of-domain coordinates")
        groups[name] = components(triangles, WELD)
    rows = []
    for role in ("lower", "upper"):
        desc = contract[role]
        group = groups[desc["mesh"]]
        idx = desc["component"]
        require(idx < len(group), f"{role} component index out of range")
        rows.append(group[idx][1])
    out = compare(*rows, contract)
    require(p.stat().st_size <= MAX_GLB and digest(p) == h, "GLB changed during analysis")
    out.update({
        "schema": SCHEMA, "asset_sha256": h, "contract_sha256": canonical_hash(contract),
        "axes": contract["axes"], "units": contract["units"],
        "declared_lower": contract["lower"], "declared_upper": contract["upper"],
        "roi_xz": contract["roi_xz"], "minimum_clearance_m": contract["minimum_clearance_m"],
        "height_tolerance_m": contract["height_tolerance_m"], "component_weld_m": WELD,
        "available_components": {k: len(v) for k, v in groups.items()},
        "decoded_mesh_triangles": {k: v[0] for k, v in counts.items()},
        "advisory_only": True,
        "scope": [
            "Triangle-pair clearance extrema on positive-area XZ overlap in declared ROI, using float arithmetic.",
            "Pair-sums are not union coverage; overlapping sheets may count the same footprint multiple times.",
            "Caller chooses component, face winding and purpose; no top-envelope, hidden-layer or underside inference.",
            "Coincident edges/points, vertical and near-degenerate projections and tiny intersection polygons excluded.",
            "No overlap is no assessment, not success. No assertion about uncovered ROI, collision, stability, rendering, art or physical contact.",
        ],
    })
    return out


def canonical_hash(contract):
    return hashlib.sha256(json.dumps(contract, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def unique_object(items):
    result = {}
    for k, v in items:
        require(k not in result, "duplicate JSON key")
        result[k] = v
    return result


def load_contract(path):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_CONTRACT + 1)
    require(len(raw) <= MAX_CONTRACT, "contract byte budget exceeded")
    c = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                   parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
    return validate(c), hashlib.sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args(argv)
    try:
        require(not opt.out.exists(), "refusing overwrite")
        contract, raw_hash = load_contract(opt.contract)
        report = analyze(opt.glb, contract)
        report["contract_raw_sha256"] = raw_hash
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        with opt.out.open("x", encoding="utf-8", newline="\n") as f:
            f.write(output)
        print(json.dumps({k: report[k] for k in
                          ("positive_area_pairs", "pairs_below_minimum_minus_tolerance",
                           "minimum_witness", "no_positive_area_overlap")}))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError,
            OverflowError, struct.error) as error:
        print(str(error))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
