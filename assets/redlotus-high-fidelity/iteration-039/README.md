# Red Lotus editable character · V256 / iteration 039

Independent organic face checkpoint based on verified V255. The user's reference is the visual target, not a texture source. The project remains an unaccepted high-resolution draft; neither the final rig nor runtime LOD is claimed.

## Native oral anatomy refinement

The V255 close-up has relatively flat, narrow vermilion and weak upper-lip relief. This experiment adds one independently reversible shape key, combining the native MakeHuman CC0 sculpt targets for upper and lower lip volume, cupid's bow, and horizontal mouth scale, with an original localized three-dimensional philtrum groove/ridges. The weight is bounded to the native mouth region; it does not repaint the lips, change the eye geometry, or change pre-existing shape key values.

Actual native affected vertices: 639, maximum displacement 1.432 mm. All non-skin points and all points outside z=.072–.113 m remain unmodified; 236 masked vermilion core vertices measure a bounding width of 38.99→40.05 mm and height of 15.11→16.11 mm. The central front surface advances .851 mm. Affected native edge length ratios are .868–2.063; this is a geometric diagnostic, not a rigging or deformation stress test. The old 44 editable face shapes and all prior assemblies are retained. The new shape remains an optional controller rather than a destructive base mesh edit.

The source is the packed editable Blender master; head GLB is an actual geometry/morph interchange proof with the original CC0 atlas, not an equivalent export of the full procedural skin shader. Previous V255 suit-shell, V254 collar, V250 brow/lid/lash, V247 eye and V236 forelock proof archives remain unchanged. The new head proof is separately recreated and reimported directly. Original private reference pixels are not included.

See actual oral-anatomy-study-v256.json, surface, assembly and source audits, independent head interchange report and rendered orthographic/close-up outputs. Recreate from V255 using build_lip_relief_v256.py; reassemble packed binaries with the restore scripts. The close-up has the same physical camera and light arrangement as preceding V252, but different sample count. The comparison is qualitative, not a strict pixel metric.

## Orthographic check with exact previous render settings
All three real views rendered at 20 samples, and pixel comparisons against V255 are available. The front mouth ROI is different (mean absolute RGB 2.79; 37 pixels differ by more than 16 in at least one channel); the eyes ROI is byte-identical, torso ROI MAE .0024. This is a small, localized improvement in geometry rather than wholesale facial redesign. The side face ROI has MAE .495 and the torso .0042. Back head and torso mean absolute difference is near zero.

## Controlled native geometry intervention
Two actual crop renders of the same master, with the new native facial shape controller toggled from 0 to 1 only. Camera, physical lights, 32-sample Cycles configuration and seed are identical. No image editing, retouching or reference pixels used. The crop visibly demonstrates a fuller upper vermilion and more defined Cupid's bow, while surrounding skin is largely retained. This is evidence of a targeted geometry change, not proof that the face matches the design reference.
