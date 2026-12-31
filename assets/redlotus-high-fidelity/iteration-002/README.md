# Red Lotus high fidelity — iteration 002 (work in progress)

Decorative digital character costume components, individually modeled with Bob 1.4. This is a reversible research milestone, not an approved replica or low-poly delivery. Each GLB has independent mesh parts and embedded PBR material values; no image textures or private references are included.

| Module | Meshes | Triangles |
|---|---:|---:|
| Knee v2 | 14 | 49,460 |
| Shin | 12 | 63,072 |
| Boot v3 | 30 | 55,180 |
| Shoulder | 7 | 9,016 |
| Spine | 13 | 31,338 |
| Collar | 14 | 74,624 |
| Abdomen | 13 | 29,912 |

The actual component renders are produced from these authored models. `boot-reference-v3.pipe` uses the two included fitted OBJ meshes; fit_boot.py documents their geometric construction (optional regeneration uses boot-fit-base.pipe exported as boot-reference.glb). The organic full-body assembly and ongoing anatomical/visual fitting are separate work, not included in this module-only snapshot. Artistic correspondence, topology cleanup, UV, baking, skeletons/weights and LOD validation remain open. Main and earlier milestone are untouched.

All assets here contain synthetic geometry and materials (no private design images). SHA256SUMS records exact assets. 
