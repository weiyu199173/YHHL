import numpy as np,json,hashlib
from PIL import Image
from pathlib import Path
R=Path.cwd();out={}
for kind in ('basecolor','roughness','specular'):
 f0=R/f'v273-skin-{kind}-uv-diagnostic.png';f1=R/f'v274-skin-{kind}-uv-diagnostic.png'
 a,b=[np.asarray(Image.open(f).convert('RGBA'),dtype=np.float32)for f in (f0,f1)]
 support=(a[:,:,3]>240)&(b[:,:,3]>240);ds=np.abs(a[:,:,:3]-b[:,:,:3]);maxd=ds.max(2);q=support&(maxd>2)
 out[kind]={'actual_size':list(a.shape[:2]),'common_opaque_pixels':int(support.sum()),'changed_gt2_pixels':int(q.sum()),'changed_gt8_pixels':int((support&(maxd>8)).sum()),'common_opaque_pixels_MAE':float(ds[support].mean()),'changed_gt2_baseline_RGB_median':np.median(a[q,:3],0).tolist()if q.any()else None,'changed_gt2_candidate_RGB_median':np.median(b[q,:3],0).tolist()if q.any()else None,'source_sha256':hashlib.sha256(f0.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(f1.read_bytes()).hexdigest()}
(R/'uv-optical-comparison-v274.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
