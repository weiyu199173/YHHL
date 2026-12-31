"""Reassemble the exact compressed, editable Blender master from the tracked byte parts."""
import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parent
info=json.loads((root/'master-v6-audit.json').read_text())
parts=sorted(root.glob('redlotus-master-v6.blend.part-*'))
assert len(parts)==13, f'Expected 13 parts, got {len(parts)}'
out=root/'redlotus-master-v6.blend'
h=hashlib.sha256()
with out.open('wb') as f:
 for p in parts:
  data=p.read_bytes();h.update(data);f.write(data)
assert h.hexdigest()==info['blend_sha256'] and out.stat().st_size==info['bytes'], 'SHA256/size mismatch'
print('Verified complete editable Blender file:',out)
