"""Fixed-camera rendered-pixel descriptive comparison, not an aesthetic or clinical score."""
from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd()
regions={'viewer_left_brow':(161,264,344,326),'viewer_right_brow':(468,264,659,326),'viewer_left_eye':(175,326,352,388),'viewer_right_eye':(456,326,641,388),'face_main':(130,240,680,810)}
a=np.asarray(Image.open(R/'v247-macro-165mm-24spp.png').convert('RGB'),dtype=float)
data={}
for v in (247,248,249,250):
 p=R/f'v{v}-macro-165mm-24spp.png'
 if not p.exists():continue
 b=np.asarray(Image.open(p).convert('RGB'),dtype=float)
 assert b.shape==a.shape
 d={}
 for name,(x1,y1,x2,y2) in regions.items():
  c=b[y1:y2,x1:x2];ref=a[y1:y2,x1:x2];y=c@np.array([.2126,.7152,.0722])
  d[name]={'dark_luma_lt_65_pixels':int((y<65).sum()),'mean_luma':float(y.mean()),'mean_abs_rgb_difference_from_v247':float(np.abs(c-ref).mean())}
 data[f'V{v}']=d
(R/'actual-groom-pixel-study-v250.json').write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=2))
