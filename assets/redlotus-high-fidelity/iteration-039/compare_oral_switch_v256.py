from PIL import Image
import numpy as np,json
from pathlib import Path
a=np.array(Image.open('v256-oral-32spp-off.png').convert('RGB')).astype(float);b=np.array(Image.open('v256-oral-32spp-on.png').convert('RGB')).astype(float);assert a.shape==b.shape
d=abs(a-b);m={}
for label,(x0,y0,x1,y1) in {'upper_vermilion':(65,61,237,97),'lower_vermilion':(67,98,235,130),'philtrum':(118,6,188,63),'outer_skin_control':(1,1,39,40)}.items():
 q=d[y0:y1,x0:x1];m[label]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
r={'same_source_shape_key_off_vs_on':True,'actual_samples':32,'resolution':[a.shape[1],a.shape[0]],'mae_full_crop_rgb':float(d.mean()),'rois':m,'not_aesthetic_score':True}
Path('oral-pair-pixel-study-v256.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
