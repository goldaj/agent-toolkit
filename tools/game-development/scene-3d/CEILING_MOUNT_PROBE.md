# Ceiling mount probe (`ceiling_mount_probe.py`)

Advisory search of small **horizontal** translations of a single declared rigid occurrence. It complements `instance_support_gap.py` (bottom contacts) and `mesh_intersections.py` (exact strict surface crossings) when an object is intentionally suspended below a floor or beam, with a known attachment cap. No GLB, plan, transform or game file is modified. Geometry can be nonconvex; absence of strict crossing does not rule out containment, coplanar contact, gaps elsewhere or instability. Native rendering and collision QA remain required.

```sh
python tools/game-development/scene-3d/ceiling_mount_probe.py scene.glb contract.json --out result.json
```

```json
{
  "schema":"ceiling-mount-probe/1",
  "mount":{"id":"lamp","mesh":"Lamp_0","translation":[3,2.4,-5],"yaw":0},
  "surfaces":[
    {"id":"roof","mesh":"Roof_0","translation":[0,0,0],"yaw":0},
    {"id":"beam","mesh":"Beam_0","translation":[0,0,0],"yaw":0}
  ],
  "support_ids":["roof","beam"],
  "cap_anchor":[0,0],
  "cap_samples":[[0,0]],
  "parameters":{"step":0.1,"max_offset":0.7,"min_embed":0,"max_embed":0.0041,"cap_radius":0.145,"cap_depth":0.0045,"cap_upper_margin":0.001}
}
```

All mesh names must be actual baked root meshes in a static, identity-transform GLB. The contract uses explicit world translation and right-handed yaw radians about +Y (same as `instance_support_gap.py` and camera diagnostics). Unsupported rotations, matrices, scaling and unknown fields are rejected, not silently ignored. Vertical coordinate and yaw are preserved throughout. `cap_anchor` and `cap_samples` are mount-local X/Z; top is the maximum Y coordinate of that mesh occurrence, so the caller must select geometry whose true attachment cap is at that elevation. Supply additional samples within the cap radius if a broader contact witness matters; all must first hit the actual mount mesh within its top cap band and then find the same selected supporting surface in the embed band. This still does not prove full-area coverage. Ceiling surfaces need not be all surfaces: obstacles can be declared without becoming selectable supports. Every surface that may interfere must be declared explicitly; no dynamic instance is inferred from a GLB name.

Search offsets on a fixed circular grid in increasing Euclidean distance (deterministic ties), including original pose. `embed=mount_y(sample)−support_y(sample)` using the actual local top-band surface at each sample, not the global maximum of the mesh; positive means the cap enters the chosen support at that sample. This matters for non-planar caps: a lower anchor cannot pass on the stronger global maximum. Candidates require a projected sample on a declared support satisfying `[min_embed,max_embed]` and no strict triangle crossing against the declared surfaces, except **all** intersection points of the chosen support within the explicit cap ROI (horizontal square ±`cap_radius` about anchor and vertical `[top−cap_depth,top+cap_upper_margin]`). The ROI is an axis-aligned bounding box, **not a disc**, and does not model the physical cap shape. The result includes supporting surface ID, sample heights, embed values, allowed cap crossing count, unexplained count, checked offsets and rejection witnesses. `candidate:null` means no admissible position within **this bounded grid and declared contract**, not an impossibility result. Always inspect the candidate and recalculate full scene pose, head/foot, route and native visual QA before adopting. If attached lighting or simulated behavior exists, move its intended dependent coordinates coherently only after that review. The utility makes no edits and does not infer a scene's actual ceiling material, wall attachment, safety or art quality.

Limits: max 500 surfaces, 1 million transformed triangles, 10 million accounted candidate and triangle/bounds visits, ratio max-offset/step ≤30, radius ≤2 game units, max 25 cap samples. Budget exhaustion errors rather than incomplete positive proof. Use a meter-based contract only when the model's units are verified. No auto-tolerance widening. Any non-coplanar crossing outside the declared cap region or with a different object disqualifies a candidate. Coplanar contacts and fully enclosed surfaces are not detected by this kernel; verify separate volumetric/native controls.

```sh
python tools/game-development/tests/test_ceiling_mount_probe.py
```

Nine neutral tests cover existing valid attachment, genuine side crossing resolved on grid, missing support, multiple samples and support selection, unknown transforms and wrong cap samples, empty-space anchor rejection, nonplanar cap local height, grid order, output no-overwrite. Fixtures are generated in memory; no project assets. Rollback: stop invoking this optional tool; use existing explicit intersection and support tools without changing asset or game files.
