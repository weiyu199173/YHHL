import json, hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
for name,meta in json.loads((d/'DENSE-BLEND-PARTS.json').read_text()).items():
    t=d/(name+'.tmp')
    with t.open('wb') as f:
        for p in meta['parts']:
            a=(d/p['file']).read_bytes()
            assert len(a)==p['bytes'] and hashlib.sha256(a).hexdigest()==p['sha256']
            f.write(a)
    a=t.read_bytes();assert len(a)==meta['bytes'] and hashlib.sha256(a).hexdigest()==meta['sha256'];t.replace(d/name)
    print(name,len(a),meta['sha256'])
