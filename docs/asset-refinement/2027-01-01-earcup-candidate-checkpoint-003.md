# 2027-01-01 — Hunyuan refinement evidence checkpoint 003 (candidate only)

Status: engineering record, **not whole-asset acceptance or release**. Neutral review log; no private input/reference images, original generated model, derived mesh, textures, renders, API information, or personal data are published here. Complete candidates and exact reproducer are privately retained.

## Observations and decision

| Revision | Scope | Evidence | Status |
|---|---|---|---|
| R07 | Independent rear crimson cable | 4,516 → 1,376 triangles; sampled geometric deviation max 0.851 mm; no nonshared intersections | Visual defect not resolved; archive only |
| R08 | Independent side-arc cable | 3,478 → 1,536 triangles, zero detected overlaps | Rejected for continued visibly suspended cable ends; not promoted |
| R08B | Complete left earcup concentric outer plate | 3,590 → 2,110 triangles; 106 original boundary edges exactly matched; no unintended overlap | Candidate; visibly cleaner ring geometry, shell seam remained |
| R08C | R08B outer seating transition | 2,534 triangles in replacement, 1,321 vertices; boundary retained. Two extra interpolation rings, 106 source-UV color samples, material roughness/metal gradient | Candidate; visible jagged dark boundary softened; surrounding fasteners, cabling and shell still incomplete |

A curved tangent interpolation trial for R08C produced two nonadjacent self-intersections. It was discarded rather than declared successful. The conservative linear interpolation trial passed the same spatial check.

## R08C engineering audit

- Retains the same 1,970,516 source triangles and every earlier patch, no source vertex or texture replacement. Two silver rings and center disk face coordinates/material properties equal R08B.
- Exact boundary: 106 source boundary edges; 8 contact pairs including shared-boundary contacts; zero nonshared intersections, zero nonadjacent self overlaps, zero overlaps with previous patches.
- Original SHA-verified compact geometry and texture payloads retained. New seating material samples boundary colors from the original UVs; a dedicated metal/roughness ramp blends source median metallic 0.0375 / roughness 0.5474 toward the existing machined material.
- Actual Blender 4.3.2 import and native .blend save/reopen: seven meshes, identical triangle-corner positions and retained original UVs (max error 0); transition UV error 0; all four packed image payloads match. Blender byte-color import quantizes by at most one sRGB code, maximum raw linear discrepancy 0.000812.
- True same-camera Cycles renders inspected. The improved edge is a local change only; no global quality claim, and no user acceptance inferred from software checks.

### Candidate file fingerprints

| Private artifact | SHA-256 |
|---|---|
| R07 compact | daa5658f0292f1ac8ade54184bccc6be5ded6fca344e8ec0a3112a9c65bc7757 |
| R08B compact | 7aae8c3c5959d60d757474a2a0666de7c90218812b8a000be59d8a5274f54ef4 |
| R08C compact | 666c8e5b0e76cf506ca0cb3bcb96aba7c35c458170e9c71e6b4156965cab6688 |
| R08C native (reopened) | a5862699c76a84a7a75a5d0831b45e0ebcc71c03c15e39696789bdf35283cd5e |
| R08C private reproducibility package | 4d0f62e637be13970a83c23822f107e4a8887b0cf1e76edab51401792a931801 |

## Next repair

Prioritize a complete, identifiable malformed structural part (for example the distorted upper silver headset attachment), using the original reference as the design authority. Preserve face, body proportions, asymmetry, and previously repaired geometry. Cable attachment and doubled/fused sections require reference-grounded structural correction; topology reduction by itself is not acceptance. Keep future native, middle/low-poly retopology, UV and baking separate from this unfinished high-detail phase.
