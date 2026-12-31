# Explicit projected contact batch (advisory)

From the repository root run:

```sh
python -B tools/game-development/scene-3d/mesh_contact_batch.py asset.glb contract.json --out report.json
```
Uses the existing analytic projected clearance kernel and region topography
probe. The caller must identify the precise welded component numbers (weld
1e-5 m, first-triangle order), face winding, support, ROI, and intended band.
The tool does not discover which geometry is furniture or cloth.

Contract schema `mesh-contact-batch/2`:
- `asset_sha256`: exact lowercase SHA-256 of local GLB.
- `toolkit_source_sha256`: exact map printed by
  `python -B -c "import mesh_contact_batch as m; print(m.hashes())"`.
- `pairs`: 1..32 explicit pair objects, each with a unique string `id`,
  `relation` ("underside_contact" or "visible_top_clearance"),
  `intent` (text explaining e.g. intended compression),
  `lower` and `upper` (each `mesh`, zero-based integer `component`,
  `facing` "up" or "down", and `purpose`).
  Lower faces up; upper down for underside contact, up for visible top.
  `roi_xz`: [[minX,minZ],[maxX,maxZ]] in metres, local Y-up.
  `band_m`: [minimum,maximum] signed upper minus lower height; max
  may be null for top-clearance but is mandatory for contact.
  `tolerance_m`: numerical tolerance (1e-9 to .01).
  `grid`: [nx,nz] integer 3..65.
A minimal synthetic pair (inside the manifest described above):

```json
{
  "id": "padded-center",
  "relation": "underside_contact",
  "intent": "Allow slight purposeful embedding in the pad center.",
  "lower": {"mesh": "support", "component": 0, "facing": "up", "purpose": "pad top"},
  "upper": {"mesh": "cover", "component": 0, "facing": "down", "purpose": "cover underside"},
  "roi_xz": [[0.1, 0.1], [0.9, 0.9]],
  "band_m": [-0.002, 0.004],
  "tolerance_m": 0.000001,
  "grid": [33, 33]
}
```

No universal band is claimed; e.g. a padded seam may intentionally be
compressed, edge drape should not be evaluated as central contact.

Analytic extrema are preserved from the official pair kernel, including
the locations and triangle indices. Coverage is the number of grid centers
with selected lower and upper surface intersections; it is not continuous
coverage or a proof of contact. The analytic kernel can find a narrow dip
missed by every grid center. Pair-sum areas are not union areas. Excluded
vertical, tiny, near-degenerate, edge-only and opposite-facing facets are
reported by the kernel. No positive-area overlap is no assessment.
Multiple overlapping surface sheets can yield multiple pair extrema; no
surface envelope or material semantics are inferred.

Inputs must be trusted, baked identity static GLBs; the decoder is not a
security sandbox. Source fingerprints identify the local trusted modules,
not a signature or guarantee of their origin. No geometry modification.
Size, triangle, position, sample, and projected-pair budgets are shared;
the final case can reach the existing per-pair budget before aggregate
rejection. Input asset and source hashes are repeated before output; the
CLI checks the raw contract bytes again. Output is exclusive-create.
No auto gate, collision/physics, textile simulation, rendering, art,
native gameplay or quality certification.

Tests: `python -B -m unittest discover -s tools/game-development/tests -p test_mesh_contact_batch.py -v`, reusing the
synthetic fixture builder from test_mesh_projected_clearance in the tests
directory (standalone reproduction may place both tests beside sources).

## Provenance and adoption

The wrapper reuses the unchanged released projected-clearance and topography kernels at Agent Toolkit revision `0e821eb7aef00fb4292af18b062fd026b441e8e6` (MIT). Ten synthetic tests and independent direct-vs-batch replay verified parity on sixteen authorized local pair comparisons across four immutable assets; all private inputs and detailed reports remain outside this repository. No universal speed claim: decoding reuse can help repeated pairs, but coverage adds work. Review input surfaces, intended bands and witness positions independently; preserve native and visual gates. Adopt only at an approved revision with local comparison. Rollback: stop invoking this optional wrapper; both existing kernels are unchanged.

Exit 0 records a completed diagnostic, including anomalies or no positive overlap; exit 2 indicates invalid or unsupported input, exceeded budgets, or output failure. Module paths are checked against the fingerprinted local sibling sources.
