# Instance support gap diagnostic (`instance_support_gap.py`)

Complement to `mesh_support_gap.py`: the latter examines components **inside a single baked mesh**, while this tool projects the bottom of one declared rigid occurrence onto selected surfaces of **other placed occurrences**. It reuses the established projected-height and bottom-sampling functions (no duplicated intersection algorithm). Useful when repetitive meshes are native instances, e.g. a cup on a separately instanced table or pastries on trays.

```sh
python tools/game-development/scene-3d/instance_support_gap.py model.glb contract.json --out result.json
```

Minimal contract (mesh names must be real baked, identity-transform root meshes in the active GLB scene, no animation/skin/morph):

```json
{
  "schema": "instance-support-gap/1",
  "objects": [
    {"id":"cup#0", "mesh":"Cup_0", "translation":[3,1.005,2],"yaw":1.5707963267948966},
    {"id":"table#0", "mesh":"Table_0", "translation":[3,0,2],"yaw":1.5707963267948966}
  ],
  "targets":["cup#0"],
  "support_ids":["table#0"],
  "parameters":{"contact_gap":0.004,"max_samples":24,"below":0.08,"above":0.03,"penetration":0.003,"base_band":0.002,"min_coverage":0.5}
}
```

The `objects` format matches `camera-diagnostic/1`: right-handed world yaw in radians around +Y, forward `x=c*x+s*z; z=−s*x+c*z`, then translation. **Adapters must use the exact game transform, not blindly pass the raw recipe yaw.** For a project where the native basis is `Basis(Vector3.UP,-recipeAngle)`, use `yaw=-recipeAngle`. Non-uniform scale, matrices and arbitrary rotation are outside contract and explicitly rejected. Unknown object and top-level fields are rejected, except optional text `role` metadata carried by the camera diagnostic adapter (ignored by geometry). Support semantics are explicit; optional `target_support_ids` maps a target ID to its own allowed support IDs, overriding the global list. A support may also be another target (never itself). An object absent from these selections cannot produce a positive witness.

The tool records a separate vertical **bounding-center** ray at the lowest target altitude and deterministic low-vertex/flat-face centroid samples within `base_band` of each target. Each sample records highest selected support triangle within `[point.y-below,point.y+above]`, its ID and original triangle index, and signed offset `point.y−supportY` in metres. Positive = sampled clearance; negative = surface lies above sample and may indicate embedment. Coverage, min/median/max, sampled gap/negative counts and classifications are reported. Center is not the sole decision: a stool can have no geometry at center while feet contact correctly. Near-contact means only that at least one sampled low point lies within threshold and enough points hit selected support (the remaining sampled gaps may be substantial; inspect `max_gap` and `sampled_gap_count`); this is **not** stability, center of mass, solid containment, interpenetration, full contact or artistic validation. Missing hits may mean omitted support or gaps outside the probe; intentional hanging/joints, rotated irregular soles and arbitrary meshes require interpretation. Intrinsic contacts among components of a single mesh remain the job of `mesh_support_gap.py`. Collision and native rendered review remain separate.

Resource guardrails: up to 20,000 declared objects, 2 million transformed triangles, 100 million support candidate-list and bounding-box visits across all targets and center/low-point probes. Each probe first checks the support bounds; every triangle visit inside a selected overlapping support is charged before looping. The report exposes `probe_checks` and limit; a contract exceeding them fails without a report rather than silently truncating. Partition large scenes by logical room/support groups and preserve declared support semantics.

Tests:

```sh
python tools/game-development/tests/test_instance_support_gap.py
```

Checks rigid yaw 0/90/180 degrees and translation/elevation, true 2 mm contact/22 mm offset, wrong rotational support and missing support, negative offset, incomplete coverage, and two feet supported with center ray through empty space; an embedded synthetic GLB CLI test also checks correct output persistence, no overwrite and unknown support IDs. The strict contract rejects `scale`, quaternion `rotation`, `matrix` and unknown schema fields. Additional witnesses exercise explicit per-target override, self-only rejection, and the aggregate probe work budget. Results in the candidate report should distinguish center witness from sampled semelle and not claim that all visible artifacts have been eliminated.
