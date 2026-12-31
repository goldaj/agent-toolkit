# Axis-aligned coplanar overlap diagnostic (experimental)

Purpose: identify positive projected triangle overlap on approximately the same axis-aligned plane within one baked local mesh. This complements non-coplanar intersection audits and can help investigate black rectangular artifacts at joints. It is an advisory report, not a proof of z-fighting or artistic quality. Surface contacts are often deliberate.

Usage with scene-3d toolkit on `PYTHONPATH` (same directory as `interior_audit.py` and `mesh_intersections.py`):

```sh
python -B coplanar_axis_probe.py candidate.glb --mesh chair_0 --out new-report.json
python -B -m unittest discover -s tools/game-development/tests -p test_coplanar_axis_probe.py -v
```

Mesh names must be unique actual named meshes; the existing decoded() contract requires exactly one identity-transformed root occurrence in the selected scene, static uncompressed triangles, no skin/morph/animation. Input must use consistent metric units if area in m² is intended. Each triangle is decoded in baked local coordinates. `--plane-eps` defaults to 1µm, `--min-area` to 1mm² projected area. This is a deliberately narrow default and not a universal visual threshold. Negative-facing pairs are reported as such, not suppressed. Candidate bins use all adjacent plane buckets, then positive AABB overlap, convex polygon clipping and absolute area. Mere edge/vertex contact has zero intersection area. The report sums positive pairwise overlap (NOT union area); it can double-count triple overlap. A finite budget rejects an over-large scan rather than silently presenting a truncated report.

Known limits: Axis-aligned approximate planes only; arbitrary rotations are explicitly out of scope. Mean coordinate bins apply tolerances, so projections can overlap without exact 3D coincidence. No inter-mesh transformed instance search, camera/material/depth-buffer context, or collision proof. No automatic reject; use artist/native review, check visibility and opposing normals, inspect joints and repair only unjustified surfaces. Regression tests cover overlap, shared boundary, offsets, opposite winding, translation, axis permutation, arbitrary non-axis orientation and budget exhaustion. Tests are synthetic, use no project assets. `--out` requires a new file to avoid overwriting evidence.
