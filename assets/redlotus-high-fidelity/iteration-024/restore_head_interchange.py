import pathlib,hashlib,json
r=pathlib.Path(__file__).resolve().parent
j=json.loads((r/'native-head-interchange-study-v208.json').read_text())
a=sorted(r.glob('native-head-interchange-v208.glb.part-*'));assert len(a)==(j['actual_glb_byte_count']+2097151)//2097152
o=r/'native-head-interchange-v208.glb';h=hashlib.sha256()
with o.open('wb') as f:
 for p in a:
  b=p.read_bytes();f.write(b);h.update(b)
assert h.hexdigest()==j['actual_glb_sha256'] and o.stat().st_size==j['actual_glb_byte_count']
print('Verified head-only morph interchange GLB:',o)
