import json
from pathlib import Path
from PIL import Image
import numpy as np
R=Path.cwd()
# Post-hoc exploratory same-camera regions around feathered forelock tips.
rois={'viewer_left_distal_fringe':[118,360,210,450],'viewer_right_distal_fringe':[632,355,690,456]}
out={}
for v in [232,233,234]:
 p=R/f'v{v}-macro-165mm-24spp.png'
 if not p.exists():continue
 a=np.asarray(Image.open(p).convert('RGB')).astype(float);o={}
 for n,(x0,y0,x1,y1) in rois.items():
  b=a[y0:y1,x0:x1];l=b@np.array([.2126,.7152,.0722]);o[n]={'dark_pixels_luma_lt_75':int((l<75).sum()),'dark_pixels_luma_lt_100':int((l<100).sum()),'mean_luminance':float(l.mean())}
 out[f'V{v}']=o
(R/'hair-pixel-study-v233.json').write_text(json.dumps({'camera':'same actual 165mm macro with fixed lights 24 samples','posthoc_rois_xyxy':rois,'results':out,'not_an_aesthetic_score_or_precise_hair_segmentation':True},indent=2));print(out)
