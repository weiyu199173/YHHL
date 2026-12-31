"""Descriptive fixed-camera actual rendered pixels, not aesthetic material validation."""
from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd();r={'left_chest_red':(267,440,345,574),'right_chest_red':(397,438,470,569),'left_sleeve_red':(106,392,168,551),'right_sleeve_red':(606,415,665,551),'left_harness_mixed':(203,454,238,519),'right_harness_mixed':(498,464,538,525),'collar_central':(358,242,407,343)}
ref=np.asarray(Image.open(R/'v252-upperbody-84mm-16spp.png').convert('RGB'),dtype=float);res={}
for v in (252,253,254):
 f=R/f'v{v}-upperbody-84mm-16spp.png'
 if not f.exists():continue
 a=np.asarray(Image.open(f).convert('RGB'),dtype=float);assert a.shape==ref.shape
 d={}
 for n,(x0,y0,x1,y1) in r.items():
  b=a[y0:y1,x0:x1];c=ref[y0:y1,x0:x1];l=b@np.array([.2126,.7152,.0722])
  d[n]={'mean_rgb':b.mean(axis=(0,1)).tolist(),'mean_luma':float(l.mean()),'bright_luma_gt_225_pixels':int((l>225).sum()),'dark_luma_lt_65_pixels':int((l<65).sum()),'MAE_vs_V252':float(np.abs(b-c).mean())}
 res['V'+str(v)]=d
(R/'actual-upperbody-pixel-study-v254.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
