# Red Lotus full high-detail editable master — iteration 003, WIP

This is the complete recovered and refined assembly, not a low-poly release or visually accepted final character. Body, modular costume, round earcups, arm and shin armor, eye meshes, independently authored hair curves, belt/attachments and visual details are present.

## Open the actual model
Clone or download **all thirteen** `redlotus-master-v6.blend.part-*` files together with `master-v6-audit.json` and `restore_master.py`. In this directory:
```
python3 restore_master.py
```
This reconstitutes the exact 26,016,362-byte compressed Blender 4.3.2 file, with SHA256 verification. Open the resulting `redlotus-master-v6.blend` in Blender. All five native texture assets are packed. Splitting only transports the exact original bytes; no geometric simplification. The source scripts document the successive recovery, fitted suit construction, and visual refinements. Reference and detected landmark coordinates are private and intentionally not included; importable complete mesh and saved model are included, without needing those references. The geometric source base and textures are MakeHuman CC0, independent costume geometries are original project modules.

## Evidence
- Reopened in Blender and inventoried: 621 objects, 527 visible mesh objects and 86 visible curve objects; over 1,007,852 evaluated mesh triangles before curve conversion.
- Original authored rounded headset/forearm/knee/shin/boot/shoulder/spine/collar/abdomen modules are included as separate editable assemblies.
- Reference-aligned image-space face adjustments: 455 then 464 valid surface control rays. V1 to V3 mean normalized 2D projected-landmark residual 3.96% to 1.55% of inter-outer-eye distance; not proof of aesthetic likeness or three-dimensional accuracy. V5 applies a second, constrained adjustment and 4500 added surface hair strands. V6 rebuilds the independent collar against the actual neck surface and retains all previous parts.
- Still open: exact artistic likeness, silhouette, realistic hair and mechanical surface detailing, topology cleanup, UV/normal/AO/PBR baking, rigging, facial animation and LOD. Never confuse the working high-detail model with accepted production assets.
- No original private design image, raw screenshot or photo-projection texture included. Five packed textures are MakeHuman CC0 system assets; see audit and provenance. Main untouched.

Actual Blender renders: `v6-front.png`, `v6-side.png`, `v6-back.png`, `v6-portrait.png`. They are the same saved v6 geometry rendered from real cameras; no concept-image compositing. Known visible discrepancies: hair needs much fuller wavy individual locks, face still not identical, collar height/shape must improve, rear armor and costume materials lack fine layered fidelity. The user explicitly has not accepted this visual candidate. Keep refining.
