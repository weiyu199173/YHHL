from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd();base=np.asarray(Image.open('v243-macro-165mm-24spp.png').convert('RGB')).astype(float)
rois={'viewer_left_eye':[210,328,321,378],'viewer_right_eye':[474,328,583,378],'face_main':[150,250,654,760]}
out={}
for v in [243,244,245,246,247]:
 p=R/f'v{v}-macro-165mm-24spp.png'
 if not p.exists():continue
 a=np.asarray(Image.open(p).convert('RGB')).astype(float);r={}
 for n,(x0,y0,x1,y1)in rois.items():
  b=a[y0:y1,x0:x1];c=base[y0:y1,x0:x1];lum=b@np.array([.2126,.7152,.0722]);d=np.abs(b-c)
  r[n]={'mean_abs_rgb_difference_from_v243':float(d.mean()),'max_abs_rgb_difference':float(d.max()),'mean_luminance':float(lum.mean()),'bright_luma_gt_190_pixels':int((lum>190).sum()),'dark_luma_lt_40_pixels':int((lum<40).sum())}
 out[f'V{v}']=r
(R/'eye-pixel-comparison-v246.json').write_text(json.dumps({'actual_same_camera_165mm_24spp':True,'posthoc_fixed_rois_xyxy':rois,'note':'Image proxies and pixel-identity comparison, not optical accuracy or aesthetic score','results':out},indent=2));print(json.dumps(out,indent=2))
