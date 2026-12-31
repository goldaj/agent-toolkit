# Mesh variation advisory (prototype)

**Question:** are identical whole-mesh templates repeated across a scene's functional zones? This is a read-only preflight, not a blocking test or art approval. It complements `interior_audit.py` shape signatures: that tool compares primary forms across interiors (normalized coordinate triangle shape); this one compares full exact embedded accessor payloads inside one declared scene, including copies named differently and exact values stored in distinct buffer layouts. A second report flags exact coordinate/index payloads with differing non-geometric attributes or material declarations (potential recolor). No image, engine, source, pose or shader equivalence is inferred.

## Run (standard library + existing toolkit GLB parser)

```powershell
$env:PYTHONPATH='<agent-toolkit>/tools/game-development/scene-3d'
python -B tools/game-development/scene-3d/mesh_variation.py scene.glb contract.json > report.json
python -B -m unittest discover -s tools/game-development/tests -p test_mesh_variation.py -v
```

Exit 0 even when advisory groups exist; exit 2 malformed/unsupported input. Contract schema:

```json
{
  "schema":"mesh-variation-advisory/2",
  "asset_sha256":"<64 lowercase hex characters of exact GLB SHA256>",
  "zones":[
    {"id":"shop","bounds":[[-5,-0.1,-8],[5,4,0]]},
    {"id":"private","bounds":[[-5,4,-8],[5,8,0]]}
  ],
  "instances":[
    {"id":"cups#0","mesh":"Cups_0","anchor":[-2,0,-3],"zone":"shop","role":"retail_stock","reason":"Repeated cups in a deliberately symmetric stock shelf"},
    {"id":"cups#1","mesh":"Cups_0","anchor":[2,0,-3],"zone":"shop","role":"retail_stock","reason":"Mirror placed stock"},
    {"id":"cups#2","mesh":"Cups_0","anchor":[1,4,-3],"zone":"private","role":"private_hero","reason":"Family keepsakes deserve review if copied from retail stock"}
  ]
}
```

The asset hash is mandatory, verified before and after the GLB parser reads inputs. Every contract, zone and instance object has exact allowed keys; unknown fields, duplicate JSON keys, malformed numeric constants fail. POSITION must be finite unnormalized float32 VEC3, all attribute counts agree, each float accessor finite, valid triangle count/indices with range and normalization checked. Unsupported skins, animation, GLB extensions rejected. The anchor must match precisely one half-open axis-aligned zone (min inclusive, max exclusive). Explicit role and reason are mandatory. `retail_stock` means intentional stock reuse, with mirrored rationale if intended; this is author-declared, not automatic inference of symmetry. `architecture` means intentional repeat fixtures, seams, structural stock. `private_hero` means a personally distinctive/hero cluster; `ordinary` covers other furniture. If all repeated members are retail or architecture, report declared reuse, not a defect flag; any private hero is review within or across zones (especially important across unrelated functional use); other mixtures get a neutral review. Role annotation may differ per instance of the same mesh. Distinct models can legitimately share some parts, and ordinary required furniture can be reused. No minimum “diversity score” invented.

## Scope and reproducibility

Within one static, embedded, uncompressed triangle GLB, SHA-256 per accessor hashes component type, shape, count, normalization and **exact per-element bytes**, excluding layout padding; metadata/attribute semantic sorted, primitive order retained; full fingerprint includes material **declaration**, not evaluated shader. Coordinate/index fingerprint excludes all other attributes. Distinct accessor IDs/strides do not mask equal values. Names are used only to resolve templates, not fingerprint. Asset SHA-256, canonical contract SHA-256 and (CLI only) raw contract byte SHA-256 emitted. Same-GLB only: texture indices and material declarations are not equivalent to decoded textures or runtime materials; numerically same coordinates with different byte order/remeshing are intentionally not normalized. Duplicate geometry baked inside a large mesh does not appear independently, nor does a visually repeated model transformed/retriangulated in vertices. Contract covers declared instances only; adapter should enumerate runtime series, with explicit exclusions elsewhere. Static node/instance transforms are deliberately not assessed. Budget limits: 512 MiB GLB, 16 MiB raw contract, 200-character IDs/names and 1024-character role reason, finite coordinate magnitude at most 1e100, 100000 rows, 1000 zones and 5 million zone comparisons, 100MB per accessor hashed, 10M contiguous or 1M strided elements, 300MB combined payload and 10000 accessor budget, stdlib only. Whole-file load follows existing toolkit parser; this is not a security sandbox. No changes to inputs.

## Results

25 deterministic synthetic fixtures passed: exact content through distinct accessor and strided layout, private hero crossing zones, recolor separate, distinct coordinate shape, invalid mesh, duplicate ID, ambiguous and missing zone, wrong declaration, missing reason, nonmutation, plus wrong asset hash, unknown instance field, duplicate JSON key, nontriangle POSITION count, invalid normalized float POSITION, nonfinite position, skin, mismatched attribute count, oversized integers/text, raw contract budget/hash, malformed accessor, invalid indices. No external assets required. The former implementation did not reject several malformed inputs; v2 tests establish only the explicit supported scope. For a project-specific benchmark, retain local input hash/contract/result and wall time; do not commit private GLBs or project-local paths here.
Potential future extension: a separate explicit transform symmetry diagnostic or quantized component submesh families, only with independently tested baked-component segmentation and calibrated design examples. Never claim these exact-mesh groups catch all repetition.
