# V281 — independent inference-guided head candidates and assembly study

This is an **unaccepted research / assembly preview**, not the finished
Red Lotus face or rig. The user explicitly found the initial complete
assembly visually strange; the older approved assets are not overwritten.
The previous technical repair V280 is preserved in fit-005.

## Actual new workflow
- Two independent full-head CC0 source meshes from Blender Studio Human
  Base Meshes v1.4.1 (animation B and sculpting C), not A or the previous
  MakeHuman-derived sculpt. Source provenance is documented in
  `neutral-source-001` at commit 3a08c639ec488bef6873b0e92e36b08858033a7b.
- Actual local CPU Face Landmarker inference with MediaPipe 0.10.32 and
  Google's Face Landmarker float16 task v1. It detected 478 3D landmark
  estimates on two frontal concept views and a near-side view. These are
  model estimates, not a scan or calibrated ground-truth reconstruction.
  Canonical pair symmetry used the official MediaPipe canonical face model.
  No reference image or per-landmark reference data was uploaded or is
  included in this public branch. The local inference output stays private.
- The near-side estimate had large scale/pose disagreement (median
  37.33 mm proxy vs 4.71 mm between the two frontal views). It was rejected
  as a geometric fit target; side reference is a visual check only.
- Actual source surface ray hits, bounded regularized RBF expression,
  eye-radius preservation, and a pinned posterior/neck field. B used 93
  source anchors, C used 95. Initial variants created new oral overlap;
  rejecting those and rigidly preserving the fragile inner oral wall
  while smoothly transitioning to the outside gave zero newly detected
  base or subdivision-2 BVH pairs on both candidates.
- Source eye and iris meshes retained independently. A transparent
  diagnostic cap on the source sclera reveals the existing internal iris;
  not final physically calibrated corneal optics.

## Results
| Mesh | Source vertices/faces | Final max move | Existing BVH base | Existing BVH subdiv2 | Newly detected |
|---|---:|---:|---:|---:|---:|
| B | 3032 / 3018 | 5.52 mm | 92 → 92 | 34 → 34 | 0 |
| C | 3088 / 3072 | 7.11 mm | 156 → 156 | 255 → 255 | 0 |

These are pre-existing oral overlap issues, not collision-free certification.
Reopened the actual native blend; source and new shape key hashes, UV and
actual mesh checks passed. Independent eyes are four meshes per scene.
On fresh actual before/after renders with the same materials and camera,
post-render local detector's frontal XZ proxy, 79 selected points:
B median 2.64 → 1.56 mm, P90 5.10 → 2.30 mm;
C median 2.72 → 1.87 mm, P90 5.22 → 3.25 mm.
B eyes proxy worsened 1.32 → 1.48 mm. These measurements are not a claim
of aesthetic success. The actual fitted B was used in an independent
assembly preview with the historical costume, headset and body. No
old face is visible in the assembled preview. User did not accept the
look: plain/rigid gaze, insufficient face refinement, and old hair/cable
placement conspicuously in need of redesign. It is only evidence for
the next improvement; no acceptance, merge to main, or release.

## Files and reproducibility
`V281-independent-BC-fit-editable.blend` has two separately editable
source/fitted head scenes with one reversible key per head. 1,093,295 B,
SHA256 882ec896fc7d07ae22e64c202efc810850e11c2e1bcd446d05f0f86b83a18bcf.
Set the V281 shape key to 0 to inspect the true independent source.
The actual source and fitted renders use identical camera and material
per view. The merged assembly renders are from actual Blender geometry,
not generated/staged image concepts; the full historical assembly copy
is retained privately for further work. No raw references are attached
or embedded in the public head artifact.

Third-party inference provenance:
- Official MediaPipe repo: https://github.com/google-ai-edge/mediapipe
  (Apache-2.0). Official documentation:
  https://github.com/google-ai-edge/mediapipe/blob/master/docs/solutions/face_mesh.md
- Model source: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
  (3,758,596 bytes, SHA256 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff).
- Canonical model source: https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/modules/face_geometry/data/canonical_face_model.obj
  SHA256 8bac80443397e113f41a8b565ea72c59390bc031d9defab289dba7bc0c54e618.
- Neither third-party model weights nor raw canonical mesh nor private
  input images/point arrays are redistributed. The editable candidate
  meshes are adapted from CC0 Blender Studio source, not copies of
  MediaPipe landmarks or canonical mesh topology. Public scripts
  assume individually authorized local source reference input.
- Run local model on source renders and authorized images with
  `detect_landmarks_local.py`, source geometry via Blender
  `render_bc_inputs.py`, then `map_bc_landmarks.py`,
  `fit_dense_landmark_field.py`, `audit_bc_candidates.py`,
  `repair_oral_fit.py`, `create_bc_review.py`,
  `verify_v281_native.py`, `evaluate_inferred_output.py`. Model weights
  and inferred point arrays must live only in authorized local directory.
