from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd()
# Exploratory post-hoc diagnostics only: common actual macro camera, fixed ROIs.
brow={'viewer_left_brow':[160,270,350,315],'viewer_right_brow':[444,269,650,315]}
eye={'viewer_left_eye':[209,328,321,378],'viewer_right_eye':[474,328,583,378]}
res={}
for v in [229,230,231,232]:
 p=R/f'v{v}-macro-165mm-24spp.png'
 if not p.exists(): continue
 a=np.asarray(Image.open(p).convert('RGB')).astype(float); out={}
 for n,(x0,y0,x1,y1) in brow.items():
  b=a[y0:y1,x0:x1];lum=b@np.array([.2126,.7152,.0722]);out[n]={'mean_luma':float(lum.mean()),'fraction_luma_lt_100':float((lum<100).mean()),'fraction_luma_lt_75':float((lum<75).mean())}
 for n,(x0,y0,x1,y1) in eye.items():
  b=a[y0:y1,x0:x1];lum=b@np.array([.2126,.7152,.0722]);mask=(lum>143)&((b.max(axis=2)-b.min(axis=2))<33)
  out[n]={'bright_low_chroma_pixel_count':int(mask.sum()),'maximum_column_bright_low_chroma_span':int(mask.sum(axis=0).max())}
 res[f'V{v}']=out
(R/'face-render-study-v232.json').write_text(json.dumps({'same_camera':True,'exploratory_ROIs_xyxy':{'brows':brow,'eyes':eye},'results':res,'not_an_aesthetic_or_anatomical_score':True},indent=2));print(json.dumps(res,indent=2))
