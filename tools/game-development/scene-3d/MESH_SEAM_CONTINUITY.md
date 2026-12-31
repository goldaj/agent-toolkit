# Mesh seam continuity (advisory)

An upper-wall/ceiling joint can visually leak through a narrow strip even when
its colliders and walking tests pass. This diagnostic samples **declared**
finite horizontal rays across a wall segment of a baked local GLB.
It does not infer a wall, ceiling, window or expected closure from geometry.
The caller identifies the exact intended joint, meshes, heights and depth
from the actual model and source. No automatic repair, gate, physics,
occlusion, watertightness or art verdict.

## Contract

```json
{
  "schema": "mesh-seam-continuity/1",
  "asset_sha256": "<exact lowercase 64 hex>",
  "regions": [{
    "id": "upper-joint",
    "meshes": ["Wall", "RoofEdge"],
    "path": [[0.02, 2.034, -0.2], [0.98, 2.034, -0.2]],
    "normal": [0, 1],
    "depth": [0, 0.4],
    "offsets_y": [-0.05, 0, 0.05],
    "samples": 41,
    "exclusions": [{
      "t": [0.4, 0.6],
      "offset_y": [0, 0],
      "reason": "declared intentional vent"
    }]
  }]
}
```

All coordinates local metres, Y up. Path endpoints (inclusive) linearly
interpolated in 3D; normal is explicit unit XZ direction perpendicular to
horizontal path. Offsets are relative to interpolated Y. Each finite ray
runs from base + normal * depth[0] to base + normal * depth[1] on exactly
one selected region. A hit includes first mesh, point and distance from
ray start. Exclusions are closed parameter intervals, with explicit
nonempty reason; excluded samples are not hits or misses, and cannot
mask other missed samples. A region with no assessed rays is explicitly
reported as such. Multiple intentional openings can be declared separately.
No transform, scene semantics, windows or arbitrary geometry inferred.

Use 1–3 height offsets deliberately: e.g. below joint, suspected slit center,
above joint. The controls should intersect selected geometry if a continuous
wall/slab edge is intended. A roof slab horizontal underside is parallel to
horizontal rays, so choose an appropriate vertical cross-section/depth and
include the actual visible edge if relevant; lack of a hit at the roof is
not itself evidence of a hole. A beam or unrelated surface in the chosen
depth range can cause a hit across a slit, so limit selected meshes/depth
and inspect misses spatially. Never use an unrelated collider as substitute
for the visible wall.

```sh
python -B tools/game-development/scene-3d/mesh_seam_continuity.py fixture.glb contract.json --out report.json
```

Asset SHA pinned and checked before/after; contract raw/canonical SHA,
duplicate JSON keys rejected, output new file only. Identity-root rigid
selected meshes reuse existing toolkit readers and BVH/ray kernels.
Declared position/index counts bounded before geometry decode, 1M triangles,
3M position counts cumulative, 512MiB GLB, 1MiB contract, 64 regions,
32 meshes, 32,768 rays and 10M candidate triangle checks. These are
operational limits for trusted project geometry, not hard isolation of
hostile file memory or malicious concurrent replacement; use immutable pins.
Ray endpoints inclusive and finite; grazing/parallel face is not a hit.
The reused ray-triangle kernel has a relative determinant threshold 1e-10,
barycentric slack 1e-8, and exact near/far comparisons on float32-decoded
geometry. Segment AABB candidates use 1e-8 m padding; borderline distance
and grazing cases are sensitive to numerical precision and sample choice.
The candidate-triangle count does not bound BVH traversal/build cost or
all decoder memory. Excluded offsets/regions are never a continuity verdict.

## Interpretation

For each offset: hit, miss, excluded and assessed counts, hit fraction
(null if no assessment), longest consecutive missed samples, sampled
run span between first/last missed points (not the proven continuous
gap length), all individual rays. Use a denser grid or offset path on
borderline results: narrow openings may fall between samples. A hit
proves an intersection of a selected triangle within range only; it does
not prove a wall is solid or fully sealed. An unexpected run of misses
is a review prompt. Confirm by the actual wall/ceiling component bounds,
source construction, and native near/broad views. A full closed strip
may be inappropriate for a real vent or deliberate opening; use explicit
exclusion, not automatic changes.

## Reproducible tests

```sh
python -B -m unittest discover -s tools/game-development/tests -p test_mesh_seam_continuity.py -v
```

10 tests: synthetic 68 mm slit and overlapping closure across three
heights; declared vent; no assessment; unrelated gap outside exclusion;
finite depth and parallel surface; explicitly rotated/translated path;
contract guards including huge integer; pinned identity embedded GLB
and transformed-node rejection; candidate work/position predecode
budget; duplicate keys/raw SHA. No game assets shipped. Real project
witnesses are retained only in the consumer scratch, not as public
toolkit fixtures. No global setting, no native or art approval.
