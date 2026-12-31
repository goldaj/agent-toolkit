# Projected surface clearance (advisory)

A narrow dip can disappear between sample centers even when all sampled heights appear clear. For a declared pair of piecewise-linear triangle surfaces, this optional tool compares their vertical height difference over **each positive-area XZ intersection polygon**. It complements sampled [region topography](MESH_REGION_TOPOGRAPHY.md) and support-gap diagnostics; it does not replace them or generate a textile, prop, standard model, physics result, coverage certificate, or artistic verdict.

## Method and explicit scope

Use the baked local Y-up metre coordinates of one pinned static GLB. The author identifies the support component and its upward-facing triangles, the second component and whether its visible top (up) or underside (down) matters, and the physical XZ rectangle where they are expected to overlap. Select a smaller justified domain to exclude intentional drape beyond a support; do not remove a known defect by silently narrowing the domain. Component indices are zero-based in the existing toolkit coordinate-welded component order (1e-5 m welding); inspect the component bounds/triangles first and retain the exact GLB SHA. A different export or weld policy may change indices. Winding is geometric, not shader normals.

For two triangles whose projected interiors overlap, both heights are affine on the common convex polygon. The difference is affine too: its minimum and maximum occur at polygon vertices, which can include intersections of triangle edges or ROI edges, not just original vertices. The algorithm clips by the ROI, uses the toolkit AABB tree projected into XZ, clips each candidate triangle-pair intersection, and evaluates the difference using barycentric coordinates. For the area below the target or negative beyond tolerance it clips that common polygon once more by the affine clearance condition. Thus a sub-grid strip can be detected without choosing grid spacing. Operations use finite Python floating-point arithmetic, not exact rational predicates: report a tolerance in metres, and inspect results near that tolerance or projected degeneracies. Coordinates outside ±10,000 m, projected area at or below 1e-12 m², and near-collinear projected triangles (double area ≤1e-10 times largest squared edge length) are bounded or excluded explicitly. Exactly vertical or opposite-winding triangles are counted as omitted. Zero-area edge/point contacts and small polygon intersections are not assessed.

This is an **all selected triangle-pairs** difference, not a highest-layer envelope solver. On two single-valued, non-overlapping-in-projection sheets, pair sums represent their overlap except numerical tolerances/exclusions; for folds, overhangs or multiple layers, the same region may be counted multiple times, and a negative difference could be intentional. The tool does not infer a support from object names, discover hidden layers, infer physical contact from projection alone, or inspect a receiver outside the ROI. Use explicit known components/winding and check the corresponding image/geometry. No positive-area overlap means **no assessment**, never a pass or evidence of complete coverage. If coverage is itself important, retain the sampled topography diagnostic or a separate coverage proof.

## Contract and execution

Create JSON using the exact hash of the target local GLB:

~~~json
{
  "schema": "mesh-projected-clearance/1",
  "asset_sha256": "<64 lowercase hex characters>",
  "axes": "Y-up/XZ",
  "units": "m",
  "lower": {
    "mesh": "Support_0",
    "component": 0,
    "facing": "up",
    "purpose": "upper face of a beveled support"
  },
  "upper": {
    "mesh": "Cover_0",
    "component": 0,
    "facing": "up",
    "purpose": "visible upper surface of the draped sheet"
  },
  "roi_xz": [[-0.50, -0.30], [0.50, 0.70]],
  "minimum_clearance_m": 0.002,
  "height_tolerance_m": 0.000001
}
~~~

If checking a solid fabric's underside against the support instead, choose upper facing "down" and document the intended contact/clearance; the interpretation is different. Positive clearance is vertical separation; negative can be a deliberate embedding. Do not select the same exact component/face twice.

~~~powershell
python -B tools/game-development/scene-3d/mesh_projected_clearance.py asset.glb contract.json --out report.json
python -B -m unittest discover -s tools/game-development/tests -p test_mesh_projected_clearance.py -v
~~~

Existing output files are never overwritten. Exit 0 means the advisory computation completed (including zero overlap or negative clearance), while exit 2 indicates invalid/malformed/unsupported input or exceeded work limits. The GLB is digest-checked before and after the analysis, and each selected local mesh must be a single identity-root occurrence. Skin/animation/extensions, transformed nodes, unsupported triangle modes, invalid accessor indices/types or nonfinite/out-of-domain data are rejected. The contract raw bytes and canonical JSON SHA-256 are both returned. Limits: 512 MiB input GLB, 1 MiB raw contract, 400,000 selected declared triangles, 1,200,000 declared positions, 2,000,000 projected candidate pairs. This is a trusted local asset diagnostic, not a memory/security sandbox. It does not repair or modify anything.

## Report

- Counts of total component triangles, selected facing, opposite winding, vertical and near-degenerate omissions, ROI-excluded triangles, participating triangles, candidate pairs, positive-area and boundary/small pairs.
- Minimum and maximum witness, XZ point, support/cover heights and triangle indices inside the declared welded components. Null extrema mean no positive-area overlap.
- Number of overlapping pairs below minimum minus tolerance, near minimum only, and negative beyond tolerance. Pair classification uses the minimum of each pair, not the whole pair's area.
- Pair-sum projected area and pair-sum clipped area below minimum minus tolerance or negative beyond tolerance. These are **not union coverage** and depend on selection; pair counts also depend on triangulation. No ratio is a guarantee of surface completeness or an art score.

## Authoring workflow and reproducibility

Before modifying a sheet, capture a close view showing the issue; pin the original asset/ROI and choose whether visible top or lower face is the relevant surface. Compare the same physical domain after targeted correction, not just more triangles or a different color. Preserve intentionally hanging edges, materials, other props and source geometry. If the support top has a bevel or other sculpted profile, use its actual surface rather than a constant bounding-box Y. If the diagnostic flags a region, use the witness to inspect the local detail; if it reports no overlap, verify alignment and expected coverage instead of treating it as success. Recheck support contacts, relief, the complete exported scene, and native close views after any repair. No obligation to use any fixed cloth or small-prop template; the metric checks the relationship between the selected surfaces only.

Nineteen synthetic fixtures cover constant surfaces with alternate diagonals, exact sign-crossing area, a narrow dip between 32 uniform sample centers, an overlap vertex created by crossing triangle edges, deliberate drape exclusion by ROI, edge/point/no overlap, top versus underside, overlapping layers and pair-sum limitation, omitted vertical/near-degenerate faces, tolerance, translation, malformed/nonfinite input, bounds, pair budget, pinned GLB, component selection, transformed/skinned/invalid accessor declarations, duplicate keys and output overwrite refusal, plus deterministic replays. The consumer's actual models, contracts, snapshots and numeric evidence remain in its own project. Remove the optional call to roll back; there is no migration or change to the original diagnostic.

Independent numerical review: 300 neutral rational-oracle triangle/ROI pairs at the origin and translated near the permitted domain limit; 166 positive overlaps and 134 zero-area cases. Observed maximum absolute discrepancies were 2.06e-12 m² for the area and 1.01e-12 m for the extrema under these fixtures, not a global precision guarantee. All 19 committed tests independently replayed.

For multiple explicitly declared pairs in the same asset, see [contact batch](MESH_CONTACT_BATCH.md), which reuses this kernel and reports sampled joint occupancy separately.
