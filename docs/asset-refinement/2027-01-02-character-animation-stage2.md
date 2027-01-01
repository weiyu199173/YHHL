# 角色第二阶段：动画拓扑与运动体系 / Animation production stage 2

1.0 M05 is a frozen high-poly master. Existing facial morphology and body proportions must not be modified. Stage 2 is retopology and validated movement before final photorealistic material work.

## 实际检查点 / Verified exploratory checkpoints

- T01: exact-position audit of the eight source modules. Original head has 1,999,964 triangles, 999,965 unique exact positions, six degenerate triangles, one connected component; after excluding degenerate triangles, no open edges and no edges incident to more than two faces were detected. Eye/oral structures are not separate ready-to-animate components.
- Independently generated head quad candidate: 14,877 vertices, 14,875 quads, no boundary or >2-face edges. Reverse sampled source vertex to candidate surface p95 = 0.00221275 in source coordinates (head height 1.06575). Native file reopened and counts verified. Automatic topology is an intermediate mesh, not accepted anatomical loops or facial rig.
- T01 body: 25-bone armature landmark guide aligned to actual master front/profile projections, reopened and bone count verified. No skin weights, finger articulation or full animation acceptance.
- T02B: isolated character-right eye proof of concept. Five source-projected eyelid rings, 320 sampled vertices, 320 quads including rim, separate eye globe and Blink prototype shape key. Full-blink corresponding aperture seam point distances = 0; outer ring displacement = 0. The neutral eye globe-to-lid gap remains unresolved at corners and the patch is not stitched into whole head; no final facial rig or visual fidelity acceptance. Native reopened successfully.

## Planned subsystems (not yet completed)

1. Body: accurate joint centers and anatomically usable topology, spine/clavicle/scapula, upper/lower limb twists, segmented individual fingers and toes, IK/FK and normalized skin weights.
2. Face: actual anatomical eyelid and lip loops, independent eyes, jaw, oral cavity, teeth and tongue, corrective facial shapes, blink/gaze/smile/speech and neutral shape preservation.
3. Hair and decorative cables: separately controlled root/segments/tip bone chains, constrained attachments and visual collision checks; real-time secondary motion adjustable for performance.
4. Rigid armor/accessories: independent rigid binding with correct joint pivots; preserve hard surfaces; no rubber-like stretching during pose tests.
5. Clothing: separate deformable layers; weights and corrective pose shapes for major folds, optionally bounded local secondary deformation; minor details represented in baked maps.

Acceptance: verify neutral appearance against source, local topology and distance error, weight sums, movement poses and collision checks, then combine subsystems, followed by UV/PBR reconstruction, high-to-mid/low baking and realistic shading. No public actual model, texture, design imagery or private archive data.

## T03–T04F · hand geometry defect and repair candidates

The original bilateral arm meshes contained five elongated digit branches and a separate thumb on each hand. This was verified with actual rendered palms and exact triangle/plane intersection contours, not inferred from a generated picture. A preliminary cut that would remove two connected branches was rejected. The later local cut removed only the duplicate long digit; source finger segments were retained and the two adjacent distal digits translated rigidly by ±0.0026 normalized assembly units, with a harmonic transition into the palm. The separated hand candidates underwent local surface reconstruction and tiny voxel artifact filtering. The frozen M05 master remains unchanged.

Both T04F candidates have four distinct elongated digit contours at seven consecutive slice heights from 0.5043 through 0.5223, plus the retained thumb. Each isolated hand is one connected component with no open or nonmanifold edges. Strict non-coplanar triangle crossing checks still found localized intersections (right 2,254, left 1,796); the candidate is therefore not accepted as animation-ready. Intermediate trials causing new finger fusion were rejected. Wrist connection, animation-specific retopology, UV/PBR recovery, detailed finger bones, skinning and grasp verification remain outstanding. The original and candidate geometry are retained privately only.

## T06Q – independent digit roots and actual isolated hand motion

A structured local rebuild replaced only the four long digit root transition areas, preserving the remaining hand geometry. In the resulting isolated hand meshes, the right/left counts are 6,738/6,689 vertices and 6,540/6,482 quads. Both are closed, with zero detected strict non-coplanar crossings between non-adjacent triangles. Eight consecutive longitudinal sections retain four distinct long digit loops, and two additional sections retain the separate thumb alongside the four long digits. This replaces the rejected earlier broad-web transition candidates.

A native 61-bone rig now includes separately weighted individual hand joints. Each isolated hand has 20 weight groups, no more than four influences per vertex, normalized weights, and distal digit assignments without unrelated digit influences. The reopened native hand-only animation was sampled at 85 frames for each hand, covering isolated digit motion, spread and grasp at tested amplitudes; the strict crossing test returned zero failures in these samples. This is not proof of collision-free motion at all poses, a completed wrist attachment or full-body animation readiness.

## T07U – high-detail companion geometry

The corrected hand's clean animation geometry remains separate from its high-detail baking companion. Sixteen independently modeled dorsal knuckle/proximal guards and local glove details were restored. Static neutral-pose checks found zero strict guard-to-skin or guard-to-guard crossings. Motion attachment, dynamic clearances, final material reconstruction and UV/baking are outstanding.

## T08 – existing body interface assessment

Actual transformed source module intersection measurements show larger overlapping regions at neck/collar and waist/pelvis, with narrower contact regions at shoulder and boot openings. These counts describe source mesh intersections, not proven visible defects: intentional layered garment and armor contacts must be distinguished from unwanted penetration before local topology repair. The immutable accepted high-poly master and approved facial features/body proportions remain unchanged.

## T09 – torso and leg topology candidates, not accepted

After cleaning four degenerate proxy triangles, QuadriFlow generated 13,801 torso quads and 17,356 leg quads on independently restored source geometry. Both projected candidates had open boundaries. A different unprojected trial with explicit hole closure yielded 16,564 torso and 17,374 leg quads, with zero boundary/nonmanifold edges, but still 603 and 610 detected strict non-adjacent intersections respectively. The torso local repair trial reduced intersections from 753 to 163 but retained nonmanifold defects. These are research candidates, not animation-ready assets; the accepted high-poly master remains untouched.

## T10–T13E – actual local knee articulation and rigid/soft separation

The first source-derived outer knee ring bands were structurally clean at rest, but ordinary two-bone weighting caused substantial crossings at larger flexion angles. The inner knee sleeve was therefore reconstructed separately from 25 actual source sections per leg (64 samples per section; 1,536 quads per sleeve). A shared native rig control drives the shin angle and matching corrective bend shapes, with the upper end anchored and the lower end tracking the shin. Independent reopening and 43 sampled frames at 0–90 degrees verified motion on both sides and detected no strict self-crossings in the two sleeves; maximum lower endpoint deviation during interpolation was 0.000554 normalized assembly units.

The front plate and outer hinge were reconstructed from measured source surface depth with independently closed volume; the lower-resolution version uses 2,256 faces per rigid piece instead of 9,120. A single rigid housing was formed by uniting the overlapping front and side reconstructions of the same original shell. The reopened T13E native candidate includes two flexible sleeves and six rigid groups. At 43 sampled frames, no strict sleeve-to-guard or guard-to-guard crossings were detected and all groups moved. Rigid edge lengths remained essentially invariant. The source diffuse appearance is temporarily projected for visual inspection, not a final UV/material or mechanical design. Inner hinge, remaining straps, knee-to-thigh/shin surface joins, full-body range of motion, and final baking remain outstanding. No private models or source imagery are published here.

## T09H/I, T14–T16B – local body, elbow and collar refinements

Cluster-based bounded repairs on the closed torso and leg topology candidates reduced detected strict intersections from 603 to 41 and from 610 to 23 respectively. These are not accepted as clean animation surfaces yet. Maximum local displacement from the unprojected candidates was 0.0035 normalized assembly units; the frozen source was not changed.

The original elbow geometry had multiple fused and disconnected contours. Each T14 inner sleeve has 25 rings, of which 11 derive from reliable source inner-wall sections and 14 are explicitly new hidden connection sections. Native corrective motion uses the same control for the forearm and the inner sleeve, with matched endpoints. The four asymmetric rigid elbow plates were reconstructed from the actual source ray depths. Ordinary half-angle rotation failed clearance; curved-center translation and a bounded rigid sliding correction were required. At the reopened T15F native candidate's 55 sampled frames over 0–120 degrees, both sleeves and all four rigid pieces moved; no strict sleeve-to-guard or guard-to-guard crossings were detected. This is a local test, not a fully connected arm, cable system or approved linkage.

Actual module-color visibility diagnostics showed skin visibly penetrating the rear and side mechanical collar. T16B uses a monotone, hidden lower-neck-only deformation, leaving every source vertex at or above 0.940 normalized height exactly unchanged, and preserving all vertical coordinates. The visible penetration was substantially reduced in the same-camera source comparison. Strict collar/head intersections decreased from 10,682 to 5,469 without new lower-head self-crossings. Remaining internal contacts require further work. The accepted master, face and body proportions remain protected; this is a separate candidate, not a final head replacement.

## T17B–T21 – connected-body development

The T17B native integration placed 16 independently developed local meshes on one 69-bone armature. Correct rest-bone orientation was essential: the first merged candidate failed elbow clearance, while explicit preservation of anatomical head/tail/roll yielded zero failures on a reopened 23-frame local sample.

T18M connects the pelvis and both upper/lower leg surfaces through new inner and outer knee ring transitions. A real C-shaped cut boundary was repaired into nested interfaces; the source outside the cut was retained except for bounded old-region repairs. A variable-curvature bend, source-derived guard mount translation and local fabric clearance corrective keys were needed. The reopened connected legs passed the 43 sampled frames over 0–90 degrees with zero detected strict self and leg-to-knee-guard crossings. This does not cover ankle/boot integration, hip motion or all poses. T18N adds temporary source diffuse vertex-color sampling for inspection, not final UV/PBR baking.

Local topology surgery reduced the torso candidate's final 41 residual crossings to zero, with no boundary/nonmanifold edges. The provisional torso skinning had no detected self-crossings in the sampled bending/twist test; torso-to-pelvis/garment interface contacts remain to be resolved. Arm candidates were independently retopologized, the obsolete hand geometry removed, and the corrected five-finger hand cuffs connected through actual wrist boundaries. The T20E candidate retains the existing hand weights; all sampled wrist seams and hand self tests passed, but elbow region/rigid guard contacts and remaining original arm carrier intersections prevent acceptance. T21 integrates the torso, a protected head topology placeholder, and rigid source shoe proxies with the single armature. Complete body clearance, cable/armor splitting, facial animation and final high-quality materials remain outstanding.
