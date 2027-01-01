import pathlib,hashlib,json
p=pathlib.Path(__file__).resolve().parent;info=json.loads((p/'lower-lash-interchange-study-v275.json').read_text());parts=sorted(p.glob('lower-lash-interchange-v275.glb.part-*'));out=p/'lower-lash-interchange-v275.glb'
assert len(parts)==(info['actual_glb_byte_count']+2097151)//2097152
with out.open('wb') as f:
 for part in parts:f.write(part.read_bytes())
assert out.stat().st_size==info['actual_glb_byte_count'] and hashlib.sha256(out.read_bytes()).hexdigest()==info['actual_glb_sha256'];print('Verified lower lash sweep GLB',out)
