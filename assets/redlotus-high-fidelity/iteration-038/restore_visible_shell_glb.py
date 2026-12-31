import pathlib,hashlib,json
p=pathlib.Path(__file__).resolve().parent;d=json.loads((p/'visible-outer-suit-interchange-study-v255.json').read_text());out=p/'visible-outer-suit-interchange-v255.glb';parts=sorted(p.glob(out.name+'.part-*'));h=hashlib.sha256()
with out.open('wb') as f:
 for q in parts:b=q.read_bytes();h.update(b);f.write(b)
assert out.stat().st_size==d['actual_glb_byte_count'] and h.hexdigest()==d['actual_glb_sha256'];print('Actual visible shell GLB verified',out)
