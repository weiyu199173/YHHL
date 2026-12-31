import hashlib, json, pathlib, sys, urllib.request, concurrent.futures,time
R=pathlib.Path.cwd();p=R/'publish-037';d=R/'remote-verification-037-initial';d.mkdir(exist_ok=True);sha=sys.argv[1]
base=f'https://raw.githubusercontent.com/weiyu199173/YHHL/{sha}/assets/redlotus-high-fidelity/iteration-037/'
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
a=json.loads((d/'texture-scan-v254.json').read_text());h=hashlib.sha256();n=0
for f in sorted(d.glob('redlotus-master-v254.blend.part-*')):
 data=f.read_bytes();h.update(data);n+=len(data)
assert n==a['bytes'] and h.hexdigest()==a['sha256']
print('actual packed master verified',n,h.hexdigest(),flush=True)
print('COMPLETE INTERIM MASTER CHECKPOINT',sha,flush=True)
