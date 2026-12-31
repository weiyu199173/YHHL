from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd();a=np.asarray(Image.open(R/'v253-collar-123mm-16spp.png').convert('RGB'),dtype=float);b=np.asarray(Image.open(R/'v254-collar-123mm-16spp.png').convert('RGB'),dtype=float);assert a.shape==b.shape
regions={'top_ring':(407,98,481,169),'middle_ring':(395,205,491,308),'bottom_ring':(403,361,482,431),'left_pod_unchanged':(80,225,265,464),'right_pod_unchanged':(590,220,805,466)}
d={}
for n,(x0,y0,x1,y1) in regions.items():
 u=a[y0:y1,x0:x1];v=b[y0:y1,x0:x1];dif=np.abs(u-v);d[n]={'MAE_RGB':float(dif.mean()),'pixels_changed_over_16':int((dif.max(axis=2)>16).sum()),'pixels':dif.shape[0]*dif.shape[1]}
(R/'collar-pixel-study-v254.json').write_text(json.dumps(d,indent=2));print(d)
