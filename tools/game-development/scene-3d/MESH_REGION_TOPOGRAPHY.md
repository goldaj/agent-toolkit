# Mesh Region Topography (advisory)

Purpose: preflight a *declared* local 3D surface, such as a cloth cover, pillow crown or tabletop group, by measuring actual mesh projections rather than counting triangles, colours, declared roles or object names. This is complementary to procedural textile authoring checks (surface winding, UVs, lower profile bound), `mesh_finish_profile` (attribute and material layer diagnostics), `mesh_support_gap` (intra-mesh vertical support), `instance_support_gap` (declared transformed supports), and `composition_diagnostic` (larger spatial program). The implementation reuses `decoded` and `projected_height` from existing tools; it does not duplicate GLB parsing or run an engine. No claim of beauty, comfort, unique function, fabric physics, contact, rendering performance, topographic material or AAA certification.

## Contract

```
{
  "schema": "mesh-region-topography/2",
  "asset_sha256": "REPLACE_WITH_EXACT_64_LOWERCASE_HEX_SHA256",
  "regions": [
    {"id":"cover-interior","mesh":"Bed_0","bounds":[[-0.50,0.704,-0.30],[0.50,0.90,0.70]],"grid":[49,49],"label":"cover above mattress"},
    {"id":"pillow","mesh":"Bed_0","bounds":[[-0.30,0.704,-0.80],[0.30,0.95,-0.45]],"grid":[49,49]}
  ],
  "pairs":[["cover-interior","pillow"]]
}
```

Replace the example `asset_sha256` value with the SHA-256 of your exact GLB before running. Run `python -B tools/game-development/scene-3d/mesh_region_topography_pinned.py asset.glb contract.json --out report.json` alongside the existing toolkit modules. Output file must not already exist. GLB SHA-256 is checked before and after the analysis and must equal the declared digest; input is a trusted immutable local artifact, not proof against concurrent adversarial file swaps. The raw JSON contract is read once, duplicate keys rejected, raw SHA-256 and canonical JSON SHA-256 both returned. The API report includes declared mesh, bounds, grid and optional label. GLB byte cap 512 MiB, contract byte cap 1 MiB. Caller defines local metres X/Y/Z, Y up, identity-root GLB mesh. Unknown fields/rotations/transforms/duplicate ids/pairs rejected; no hidden node placement assumptions. `label` is supplied by the author and not evaluated. Paired grids must have identical integer dimensions (3–65 each), comparisons use same normalized XZ row/column coordinates and respective declared Y intervals. Limits: 64 regions/pairs, 65,536 total sample centers, 6M triangle scan count, 1M total selected triangle load and 3M declared float32 VEC3 positions (prechecked via accessor count before decoded triangle tuple/position allocation), 20M candidate projection tests. The GLB parser still loads the local file and vertex accessors; do not confuse these budgets with hard untrusted-file memory isolation.

## Readout

- Grid is cell centers, not vertices; each cell stores the highest triangle intersection inside the explicit Y slice or null if none. The slice excludes the actual top of support by a small, declared margin when testing a covering surface. Barycentric projection reuses the existing relative determinant/inside tolerance 1e-9; Y boundaries are exact numeric comparisons with the decoded float coordinates. A surface nominally on the boundary can be excluded by float32 rounding, so choose and document a measurable margin, not exact equality. Vertical triangles can be missed; crossing triangles are sampled at a point only. Narrow gaps below grid resolution can be missed. Re-run with a second denser grid/origin where a conclusion is sensitive. Never mistake missing hit for proven a hole unless the ROI is expected to be occupied and other evidence confirms the underlying surface is visible. Below-slice, above-slice and missing mesh all yield no hit; the report doesn't tell which.
- `hit_fraction`, `height_relief_p95_minus_p05`, and `center_median_minus_border_median` quantify the actual occupied projection, vertical range, and local crown (inner half by each axis vs outer cells). Adjacent X/Z height gradients compare only hit-to-hit neighbours and include abrupt object boundaries, not true surface normals or material roughness. Units are local metres and metre/metre. `None` means no corresponding observation; no synthetic zero.
- Pair `footprint_jaccard` and common hit count describe shape overlap; `normalized_top_height_*` compare heights using each region's declared Y interval. Equal geometry but distinct colours gives an identical profile; different normalization extents can change comparison. A difference may be size, elevation, shape or author ROI choice, not semantics. For meaningful controlled A/B, use same physical region and grid; for a shape-normalized comparison use justified matched support-relative boxes/axes. No threshold translates to an art grade; use named usage evidence and rendered views independently. Two props with different function can share silhouette, two shapes can share a function.
- Does not inspect underside, material, texture, colour, actual renderer facing/occlusion, collision, stability, internal cavity, or thickness. A vessel may appear occupied from above while fully hollow: verify actual mesh cross-section or native view, independently of this tool.

## Authoring complement

An authoring-side procedure may enforce a lower height bound within the expected covered footprint, but intentionally hanging geometry may extend beyond it. Exported projection profiles provide independent evidence after triangulation; surface coverage is measured in the declared ROI only. No universal 100% threshold is appropriate.

## Synthetic tests

`python -B -m unittest discover -s tools/game-development/tests -p test_mesh_region_topography_pinned.py -v` (module search path includes existing toolkit). Fixed fixtures cover: flat plane and triangulation-invariant sampling (4 vs 19 subdivisions), rounded bump vs flat plate, intentional missing patch in expected complete cover, exclusion of below-slice support, topmost multi-layer selection, vertical-only and empty samples, translation and matching normalized scaling, unknown transforms/malformed contracts, duplicate ids/pairs and sample/compute limits. 12/12 pass, including identity GLB ingestion, transformed-node refusal, required asset digest, unique JSON keys, exact raw/canonical contract hashes, predecode budget, and explicit false-negative slit/normalization/hidden-layer demonstrations (32 cells miss a 2mm slit, 65 detect it; equal plane y=.3 normalized against different declared Y bounds gives MAE=.3; lower hidden plane does not change highest profile). No artistic labels or reference assets in fixtures.

## Practical examples and interpretation

- A deliberately hidden gap under a fabric covering produces missing samples in a slice just above the support. Re-run the same pinned ROI before/after a correction, and confirm visually: a measured improvement to complete coverage in an expected complete patch is useful evidence, not proof of no collision or textile correctness.
- A rounded pillow crown can exhibit a positive center-minus-border height median and greater robust vertical relief than a flat box. This is a geometric shape distinction, not a universal softness score. A geometrically flat but padded hand-made cushion could be valid and a hard decorative dome could have high relief.
- Two linen objects, a letter/case or lamp/notebook can be compared using named region pairs to audit physically different height/footprint patterns. Do not infer identity or function from the result. Inspect the visible construction, seams, support, actual native lighting, and the explicit narrative use.
- A production discipline can nominate one cover patch, one pillow patch and one or two private tabletop props, define the expected coverage and the margins, compare versions in the same grid, and keep the output digest and native close/broad views. A warning should guide a specific inspection, not automatically accept or reject a scene.
