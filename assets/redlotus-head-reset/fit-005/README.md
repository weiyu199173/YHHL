# V280 — posterior orbital wall repair (fit-005)

This is a geometry/topology-quality repair on the independent CC0 head route,
not a claim that the character face matches the private design or has been
accepted. V279 is immutable at commit 9fbb4db900fb07db7649985f31ba0f484f59b16a.
The old facial route and main are untouched. No body rig, mouth interior,
teeth, tongue, skin texture, makeup, hair or hardware were added.

## Diagnosis
V279's actual A03 base cage has 108 nonadjacent BVH triangle overlap pairs
(65 orbital, 43 oral). The subdivided cage at level 2 has 203 orbital pairs;
the actual A05 dense head had 424, all concentrated behind the eyeballs
with nearly opposite normals. Cross sections expose a folded inner wall,
not a visible facial-surface collision. A smooth normal-offset test (eight
amplitudes per mesh) made the overlap worse and was rejected.

## Repair
Identify a connected posterior patch behind each eye at y > 12.5 mm. Verify it
is a topological disk (Euler characteristic 1 and one simple boundary cycle).
With every boundary vertex fixed, solve a uniform graph-Laplacian harmonic
coordinate map on the disk. Add a smooth 2.5 mm depth term to the interior
using the unit-circle harmonic coordinates. No faces or vertices are removed
or added, no topology changes or fake render adjustments, no source UVs changed.
All other actual evaluated coordinates remain bit-for-bit unchanged. The
repaired quads can be triangulated differently by Blender; both the fixed
original triangulation and actual newly evaluated triangles were tested.
This is a local anatomic surface simplification, not an anatomical or
medical model, and the original UV parameterization is retained despite
local metric stretch. It is not a final rig certification.

## Actual result
- Cage A03: 3706 vertices, 3681 faces, 177 posterior interior vertices moved,
  3529 unchanged. Source 108 → 43 overlap pairs; the remaining 43 are the
  pre-existing **oral cage** pairs. Level 2 and level 3 of the repaired cage
  both have zero detected non-adjacent BVH overlap pairs.
- Dense A05: 231278 vertices, 231019 faces, 13316 posterior interior vertices
  moved, 217962 unchanged. Actual evaluated triangles 462038, source 424 →
  0 detected non-adjacent BVH overlap pairs. Independent eye geometry,
  UV, original outer face, and single 516-edge neck ring preserved.
- Changed triangles remain posterior to the actual eye meshes by a conservative
  y-axis clearance bound (minimum ~0.768 mm on dense, ~0.865 mm on cage).
  This does **not** prove eye-lid contact/animation or all inter-object collision
  clearance, and BVH checks are not mathematical certification.
- Every source state remains reversible. A03: toggle its new repair key.
  A05: keep V279 direct sculpt value 1, toggle the posterior repair from 0 to 1;
  the repair is relative to that sculpt key. To see the raw original V278 basis,
  turn **both** keys off. Default is repair on. The original V279 file also
  remains available.

Read V280-final-audit.json and V280-reopen-proof.json for actual file and
evaluated geometry metrics. Section plot uses actual mesh-plane intersections;
the neutral 105mm render is an exterior comparison, not an aesthetic claim.

## Native asset
Download DENSE-BLEND-PARTS.json and every numbered .part file in this folder,
then run:
```sh
python reassemble_dense_asset.py --directory . --out V280-orbital-wall-repair-editable.blend
```
Full file: 18,580,791 bytes, SHA256
c24e97429a24e3f4914d252d8b247445817cb5da53dae5751d919bc51bc5cd7a.

## Reproducibility
The original source is Blender Studio Human Base Meshes v1.4.1, CC0;
see neutral-source-001 for official source provenance. Prior V279 native
asset can be reassembled from fit-004. Scripts expect the historical
working directory with fit-004/V279...blend and a writable fit-005/
folder. Run probe_contact.py in Blender 4.3, harmonic_orbit_patch.py in
Python with NumPy/SciPy, audit_harmonic_trials.py and finalize_v280.py in
Blender, then verify_v280_reopen.py/render_v280.py in Blender.
The actual overlap detection and rejection trials are recorded. No private
design images, landmarks, model credentials, audio or private text are used
or included in this public result.
