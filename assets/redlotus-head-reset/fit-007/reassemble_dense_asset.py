"""Reassemble the actual native Blender asset from ordered public blob
parts. The full file is also saved directly in the user's private Library.
Fail closed on missing or corrupt parts; no network or execution on input."""
from pathlib import Path
import argparse,hashlib,json,os
p=argparse.ArgumentParser();p.add_argument('--directory',default='.',help='Folder containing manifest and part files');p.add_argument('--out',default='V282-raw256-six-independent-clay-studies.blend');a=p.parse_args()
base=Path(a.directory);m=json.loads((base/'DENSE-BLEND-PARTS.json').read_text())
out=Path(a.out);tmp=out.with_name(out.name+'.tmp')
if out.exists():
 if hashlib.sha256(out.read_bytes()).hexdigest()==m['sha256']:print('Already verified',out);raise SystemExit
 raise SystemExit('Refusing to overwrite a different file')
h=hashlib.sha256();total=0
try:
 with tmp.open('wb') as f:
  for rec in m['parts']:
   name=rec['name'];assert Path(name).name==name
   b=(base/name).read_bytes();assert len(b)==rec['bytes'] and hashlib.sha256(b).hexdigest()==rec['sha256'],name
   f.write(b);h.update(b);total+=len(b)
 assert total==m['bytes'] and h.hexdigest()==m['sha256']
 os.replace(tmp,out);print('Verified native Blender file',out,total,h.hexdigest())
finally:
 if tmp.exists():tmp.unlink()
