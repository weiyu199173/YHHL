# V282 — six untextured raw generated meshes (failed quality study)

Actual independent geometry-only meshes from the MIT TripoSR model
(open weights and source, official https://github.com/VAST-AI-Research/TripoSR
and https://huggingface.co/stabilityai/TripoSR). CPU inference was performed
locally. Six independent surfaces represent a face, a head/headset, a full
character, a bust, a shoulder plate and an earcup; each was generated from
an authorized local reference. The six shapes are rough, fused and
not suitable as the character's final detailed model. No aesthetic
acceptance, rig, UV, material or main merge. The user received visual
review privately. No image inputs, output colors, raw landmark data,
private diagnostic files or image evidence are included in this public
directory. No external commercial Tripo model is included.

The native asset was reopened and audited: six scenes; vertex and triangle
hashes exact; no vertex colors or UV maps, no embedded images, text
or external libraries. See the aggregate model geometry audit and
reopen proof. The full native file is 16,270,631 bytes, SHA256
8a55ad237191346f957114a595b8f5afbd25a53ac48b9d98e879f28ff80515e5.
Download DENSE-BLEND-PARTS.json, each listed native Blender part and
reassemble_dense_asset.py. Reassemble:
```sh
python reassemble_dense_asset.py --directory . --out V282-raw256-six-independent-clay-studies.blend
```
The native manifest contains only the ordered public geometry-only asset
parts; it contains no reference or diagnostic image filenames.
The full local research state remains privately archived.
