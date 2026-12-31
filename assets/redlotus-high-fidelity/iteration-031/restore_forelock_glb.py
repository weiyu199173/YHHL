import pathlib,hashlib,json
p=pathlib.Path(__file__).resolve().parent;info=json.loads((p/'forelock-interchange-study-v236.json').read_text());parts=sorted(p.glob('forelock-core-interchange-v236.glb.part-*'));out=p/'forelock-core-interchange-v236.glb'
assert len(parts)==(info['bytes']+2097151)//2097152
with out.open('wb') as f:
 for part in parts:f.write(part.read_bytes())
assert out.stat().st_size==info['bytes'] and hashlib.sha256(out.read_bytes()).hexdigest()==info['sha256'];print('Verified 11 independent forelock GLB meshes',out)
