import numpy as np,json
from PIL import Image
from pathlib import Path
R=Path.cwd();out={}
for v in [235,237,238,239,240]:
 p=R/f'v{v}-macro-165mm-24spp.png'
 if not p.exists():continue
 a=np.asarray(Image.open(p).convert('RGB')).astype(float);b=a[598:713,272:523];r,g,bl=b[:,:,0],b[:,:,1],b[:,:,2];l=b@np.array([.2126,.7152,.0722]);mask=(r-g>47)&(r-bl>33)&(l<160)&(l>55)
 cols=np.where(mask.sum(axis=0)>8)[0];rows=np.where(mask.sum(axis=1)>15)[0]
 res={'lip_chroma_mask_pixels':int(mask.sum()),'lip_mask_width_px':int(cols[-1]-cols[0]+1)if len(cols) else 0,'lip_mask_height_px':int(rows[-1]-rows[0]+1)if len(rows) else 0}
 for n,(x0,y0,x1,y1) in {'left_eye_white':[210,328,321,378],'right_eye_white':[474,328,583,378]}.items():
  b=a[y0:y1,x0:x1];lum=b@np.array([.2126,.7152,.0722]);mask=(lum>143)&((b.max(axis=2)-b.min(axis=2))<33);res[n]={'bright_low_chroma_pixels':int(mask.sum()),'mean_luma':float(lum.mean())}
 out[f'V{v}']=res
(R/'face-render-study-v239.json').write_text(json.dumps({'camera':'same actual 165mm 24spp macro','note':'posthoc mask proxies, not anatomical or aesthetic scoring; V235 hair geometry equals V236 after verified key repair','results':out},indent=2));print(json.dumps(out,indent=2))
