import pathlib,hashlib,json
p=pathlib.Path(__file__).resolve().parent;info=json.loads((p/'crown-microbundle-interchange-study-v258.json').read_text());parts=sorted(p.glob('crown-microbundle-interchange-v258.glb.part-*'));out=p/'crown-microbundle-interchange-v258.glb'
assert len(parts)==(info['actual_glb_byte_count']+2097151)//2097152
with out.open('wb') as f:
 for part in parts:f.write(part.read_bytes())
assert out.stat().st_size==info['actual_glb_byte_count'] and hashlib.sha256(out.read_bytes()).hexdigest()==info['actual_glb_sha256'];print('Verified groom GLB',out)
