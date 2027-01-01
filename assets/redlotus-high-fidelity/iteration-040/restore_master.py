"""Reassemble exact packed editable Blender master from all tracked parts."""
import pathlib,hashlib,json
root=pathlib.Path(__file__).resolve().parent
audit=root/'master-v257-audit.json';info=json.loads(audit.read_text() if audit.exists() else (root/'texture-scan-v257.json').read_text());info['blend_sha256']=info.get('blend_sha256',info.get('sha256'))
parts=sorted(root.glob('redlotus-master-v257.blend.part-*'))
assert len(parts)==(info['bytes']+2097151)//2097152, 'incomplete parts'
out=root/'redlotus-master-v257.blend';h=hashlib.sha256()
with out.open('wb') as f:
 for p in parts:
  data=p.read_bytes();h.update(data);f.write(data)
assert h.hexdigest()==info['blend_sha256'] and out.stat().st_size==info['bytes'], 'invalid SHA256/byte count'
print('Verified complete editable Blender file:',out)

