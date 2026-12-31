# Red Lotus complete editable master — iteration 004 (V13; WORK IN PROGRESS)

Following the user's feedback that the earlier model is far from the original design, this iteration builds on exact V6 (iteration-003), not a new low-poly character. It remains an unaccepted modeling study. No production rig, UV/PBR baking or LOD claim.

## Reassemble and open
Download/clone all **15** `redlotus-master-v13.blend.part-*` files, `master-v13-audit.json` and `restore_master.py`; run `python3 restore_master.py` in this directory. The reconstructed native Blender 4.3.2 file has 30,828,926 bytes, SHA256 `e61fb3d7d03d6e0c4f2bcca4e648665efd142349ebf6e09bf8570496a4fcd794` exactly. Parts are only a lossless transport of the complete compressed file, not simplified geometry. All five licensed native CC0 textures are embedded. Open the reconstituted .blend; independent removable armor meshes and curve/hair groups remain editable.

## CAD/artistic changes
- Remounted 13 original separate spine parts to actual anatomy and added raised individual spine segments, fitted harness ribs, layered rear shoulder leads, cyan core, bright waist clasp, rear calf and forearm shells, and posterior scarlet garment seams. 
- Adjusted continuous hand geometry relative to the reference wrist-to-tip ratio: visible length from ~0.212 m to ~0.155 m; preserved a hidden complete anatomical source and independent glove pieces. 
- Mirrored 16 actual rounded earcup silver crescent/fastener pieces toward the rear; added adaptive curved side calf/forearm shields, circular knee and ankle ornaments, and fitted boot silver toe caps. Eight adaptive lateral panels mounted by real ray intersections in V11.
- Refined face by 463 valid control hits and 3860 vertices in V11, mean displacement 0.683mm. Previously measured eye-normalized 2D landmark residual from 3.96% (V1) to 1.20% (V10) on fitted projection, not an assessment of 3D identity or aesthetic acceptance. 
- Replaced four prior planar cable loops with five independently named 3D smooth sweep paths and actual fittings. Split wavy rear hair into multiple improved locks; side and scalp hairs, actual micro brow/lash curves, and two independent cheek marker segments.
- Independently reopened and audited: 1105 objects / 850 visible mesh objects / 183 visible curves, 1,262,680 evaluated mesh triangles before curve conversion. Original references and private landmark arrays are intentionally absent. All packed images are only five MakeHuman CC0 native texture files verified by exact hashes. Source Python stages refer to private fitted coordinates where applicable; complete saved native model requires none of them.

All artwork remains unaccepted. Known remaining gaps: hair bundles still too artificial compared with original, fine facial likeness (not only landmarks), realistic panel wear and nuanced material shapes, glove/hand position, broad shoulder and torso proportions. Continue iterative physical mesh refinement. Main untouched.

Files include actual same-version real Blender renders, incremental source and measured audit; no concept-image compositing.
