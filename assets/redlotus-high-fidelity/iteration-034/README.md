# Red Lotus high-fidelity editable character · V247 / iteration 034

Independent candidate based on validated V243, not final visual acceptance. Main and earlier checkpoints untouched.

V244 separates the original merged eye mesh into two real inner eyeball meshes (276 vertices each) and two outer corneal shells (256 vertices each). Actual original world-space geometry difference < 1e-9 m; original UVs unchanged. Each cornea follows its own provisional globe gaze pivot; original merged mesh retained in the hidden recovery collection. Identical-camera macro images are almost pixel-identical to V243 before material changes.

V245 tests a physical glass BSDF blended with the earlier bounded corneal shader (IOR 1.336, roughness 0.035, mix .38). V246 introduces subtle radial iris fibers and bounded bump using the original atlas UVs; sclera/pupil remain protected. V247 reduces the glass contribution to .18: eye ROI bright pixels (L/R) 47/50 in V245 -> 30/43 in V247 (V243 26/36), while retaining the actual independent corneas and iris shader. These are lighting-dependent image statistics, not optical calibration or aesthetic acceptance. All variants' genuine same-camera renders retained. Macros are 24-sample, not denoised.

Actual separate nine-degree globe rotations move the attached corneal vertex 2.08 mm (L) and 1.93 mm (R), opposite eye transform error zero, restored transform error zero. Actual standard glTF eye geometry/UV/hierarchy re-import proves 4 eye meshes, 2 cornea/globe parent links and KHR_materials_transmission. It uses a PBR proxy, not exact Cycles material. Full expression or complete gaze rig not yet validated.

Assembly comparison: 1,502 common independent objects unchanged, one merged eye replaced by four objects; 44 facial shape keys and 11 independently exportable forelock morphs preserved. Packed master 74,995,185 bytes; 1,128 mesh objects and 379 curves, 2,322,530 evaluated mesh triangles excluding curve conversion. Five original CC0 textures byte-identical, no private source images embedded. Exact orthographic full-body views retain all visible parts, with render-copy-only lower hair tessellation for memory economy.

Run `python restore_master.py`, `python restore_head_glb.py`, `python restore_forelock_glb.py`, `python restore_eye_glb.py` to reconstruct/verify the complete master and interchange proofs. To reproduce from V243, execute the V244–V247 corresponding source scripts. See ASSET-PROVENANCE.md. Full rig, final optics, UV/PBR atlas baking and runtime LOD remain unverified.
