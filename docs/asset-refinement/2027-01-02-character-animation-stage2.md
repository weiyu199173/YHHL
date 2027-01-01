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
