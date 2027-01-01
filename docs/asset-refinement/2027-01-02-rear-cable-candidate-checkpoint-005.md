# 2027-01-02 — Hunyuan structural refinement candidate checkpoint 005

Status: local candidates, not user-accepted final assets. Parent checkpoint 004. Original face and body proportions remain locked.

## R12 — Complete first-side outer cable
- Replaced remaining 14,286 retained source triangles of the fused lower lead, as well as the previous 3,342-triangle preliminary patch, with a continuous 6,200-triangle cable.
- Reused the already verified ear-side interface; the two boundary rings total 40 edges with matching position and opposite winding.
- Mesh collision audit: 5 shared-contact pairs; 0 nonshared source intersections, 0 prior patch overlap, 0 nonadjacent self intersections.
- Compact candidate SHA-256: `6a5bbd6d5a4447a16b1c6bc739b2507a5189e63e4c653ed68cd2b433e73f4d72`.

## R13 — First independent rear cable
- The design contains multiple distinct leads. A fully disconnected 3,730-triangle cable was replaced without deleting the separate 3,478-triangle cable.
- Two distinct shell mounting regions (25 and 50 source triangles); replacement 3,265 triangles; exact 39-edge opposed boundary.
- Mesh collision audit: 5 shared-contact pairs; 0 nonshared source intersections, 0 prior patch overlap, 0 nonadjacent self intersections.
- Compact candidate SHA-256: `6515b89e639000c4ce430b4a340ca44c6111c345acd9baf973d8ab1f5ffbc75b`.

## R14 — Second independent rear cable
- Replaced the remaining 3,478-triangle totally disconnected source lead and two new independent mounting regions (55 and 39 faces), preserving R13 and all earlier patches.
- Continuous swept rear cable: 4,046 triangles; exact 38-edge opposed boundary. Mesh collision audit: one shared-contact pair; zero nonshared source intersections, previous patch intersections and nonadjacent self intersections.
- Retained source faces: 1,918,525, unchanged positions and UV. Total active triangles: 1,944,415. Native Blender reopen: 12 mesh components, exact corner positions, original UVs and five packed image bytes; new color quantization not more than one sRGB code.
- Compact candidate SHA-256: `88872f2ec2e748e152fe1716bfe8b4bf077b03f483a74d892d3c479524c4a695`.

## Review / limits
- Actual same-view side, three-quarter front and rear renders were generated. Two original dangling diagonals were replaced with independently connected rear curves. Candidate seats follow the concept's structure but are not claimed to reproduce exact original sockets. Other dangling/fused crown and hair-region routes, rigid shell defects, hair and clothing topology remain uncorrected. No whole-character acceptance.
- R12 and R13 native and reproduction assets are privately backed up; R14 was generated and reopened locally, but private asset upload was blocked by storage quota. R14 is reproducible from the R13 parent and retained local construction data; do not describe it as a remotely backed-up asset.
- No private reference pixels, source models, derived mesh assets, or user information are included in this public checkpoint.
