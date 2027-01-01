from PIL import Image
from pathlib import Path
import numpy as np,json,hashlib
R=Path.cwd();results={}
regions={'front':{'mouth':[400,212,441,244],'eyes':[380,167,462,201],'torso':[320,290,530,530]},'side':{'face':[343,168,385,251],'torso':[335,291,480,526]},'back':{'head':[325,90,514,270],'torso':[294,288,545,552]}}
for v,rois in regions.items():
 x=np.array(Image.open(R/f'v255-{v}.png').convert('RGB')).astype(float);y=np.array(Image.open(R/f'v256-{v}.png').convert('RGB')).astype(float)
 assert x.shape==y.shape
 d=np.abs(x-y);r={}
 for name,(xa,ya,xb,yb) in rois.items():
  q=d[ya:yb,xa:xb];r[name]={'roi_xyxy':[xa,ya,xb,yb],'absolute_mean_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 results[v]={'full_mae':float(d.mean()),'rois':r}
(R/'ortho-pixel-study-v256.json').write_text(json.dumps({'baseline':'V255','candidate':'V256','same_camera_samples':20,'actual_render_pixel_difference_not_aesthetic_score':True,'views':results},indent=2))
print(json.dumps(results,indent=2))
