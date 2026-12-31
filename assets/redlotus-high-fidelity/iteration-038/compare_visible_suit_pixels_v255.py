"""Actual V254/V255 same-camera 16spp descriptive pixels, not beauty score."""
from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd();a=np.asarray(Image.open(R/'v254-upperbody-84mm-16spp.png').convert('RGB'),dtype=float);b=np.asarray(Image.open(R/'v255-upperbody-84mm-16spp.png').convert('RGB'),dtype=float);assert a.shape==b.shape
regions={'left_chest_red':(267,440,345,574),'right_chest_red':(397,438,470,569),'left_sleeve_red':(106,392,168,551),'right_sleeve_red':(606,415,665,551),'left_harness_mixed':(203,454,238,519),'right_harness_mixed':(498,464,538,525),'collar_central':(358,242,407,343),'face':(299,30,459,200)}
d={}
for k,(x0,y0,x1,y1) in regions.items():
 u=a[y0:y1,x0:x1];v=b[y0:y1,x0:x1];dif=np.abs(u-v);l0=u@np.array([.2126,.7152,.0722]);l1=v@np.array([.2126,.7152,.0722])
 d[k]={'before_mean_rgb':u.mean(axis=(0,1)).tolist(),'after_mean_rgb':v.mean(axis=(0,1)).tolist(),'before_mean_luma':float(l0.mean()),'after_mean_luma':float(l1.mean()),'before_bright_pixels':int((l0>225).sum()),'after_bright_pixels':int((l1>225).sum()),'MAE_RGB':float(dif.mean()),'pixels_changed_over_16':int((dif.max(axis=2)>16).sum())}
(R/'visible-suit-pixel-study-v255.json').write_text(json.dumps(d,indent=2));print(d)
