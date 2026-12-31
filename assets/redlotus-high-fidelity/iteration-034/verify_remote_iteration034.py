import hashlib, json, pathlib, sys, urllib.request, concurrent.futures,time
R=pathlib.Path.cwd();p=R/'publish-034';d=R/'remote-verification-034';d.mkdir(exist_ok=True);sha=sys.argv[1]
base=f'https://raw.githubusercontent.com/weiyu199173/YHHL/{sha}/assets/redlotus-high-fidelity/iteration-034/'
manifest=sorted(f for f in p.rglob('*') if f.is_file())
def get(f):
 rel=f.relative_to(p);u=base+str(rel)
 for attempt in range(4):
  try:
   with urllib.request.urlopen(u,timeout=70) as resp:data=resp.read()
   assert data==f.read_bytes(),f'byte mismatch {rel}'
   q=d/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
   return (str(rel),len(data),hashlib.sha256(data).hexdigest())
  except Exception:
   if attempt==3:raise
   time.sleep(1+attempt)
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
 results=list(ex.map(get,manifest))
print('byte-exact remote files',len(results),'bytes',sum(x[1] for x in results),flush=True)
a=json.loads((d/'master-v247-audit.json').read_text());g=json.loads((d/'native-head-interchange-study-v247.json').read_text())
f=json.loads((d/'forelock-interchange-study-v247.json').read_text())
e=json.loads((d/'eye-layer-interchange-study-v247.json').read_text())
for prefix,num,h in [('eye-layer-interchange-v247.glb.part-',e['actual_glb_byte_count'],e['actual_glb_sha256']),('forelock-core-interchange-v247.glb.part-',f['bytes'],f['sha256']),('redlotus-master-v247.blend.part-',a['bytes'],a['blend_sha256']),('native-head-interchange-v247.glb.part-',g['actual_glb_byte_count'],g['actual_glb_sha256'])]:
 h1=hashlib.sha256();n=0
 for f in sorted(d.glob(prefix+'*')):
  data=f.read_bytes();h1.update(data);n+=len(data)
 assert n==num and h1.hexdigest()==h
 print(prefix,n,h,flush=True)
print('COMPLETE',sha,flush=True)
