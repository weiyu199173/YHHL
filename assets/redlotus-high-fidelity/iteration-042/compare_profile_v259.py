from PIL import Image
import numpy as np,json
from pathlib import Path
x=np.array(Image.open('v258-crown-profile-85mm-16spp.png').convert('RGB')).astype(float);y=np.array(Image.open('v259-crown-profile-85mm-16spp.png').convert('RGB')).astype(float);assert x.shape==y.shape;d=abs(x-y);r={}
for k,(x0,y0,x1,y1)in {'crown_volume':[413,80,586,232],'earcup_control':[275,240,489,438],'face_control':[518,340,579,516],'ponytail_control':[50,240,255,600],'shoulder_control':[170,624,480,820]}.items():
 q=d[y0:y1,x0:x1];r[k]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
a={'source_versions':['V258','V259'],'same_camera_lights_samples':16,'full_rgb_mae':float(d.mean()),'rois':r,'not_aesthetic_score':True};Path('crown-profile-pixel-study-v259.json').write_text(json.dumps(a,indent=2));print(json.dumps(a,indent=2))
