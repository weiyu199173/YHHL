from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd()
pairs={'macro':('v256-macro-165mm-16spp.png','v257-macro-165mm-16spp.png',{'left_cheek':[95,407,300,679],'right_cheek':[492,410,704,679],'jaw':[177,595,626,788],'eyes':[187,285,641,399],'lip':[307,616,481,690],'forehead':[330,177,547,281],'collar':[294,832,508,938]}),'front':('v256-front.png','v257-front.png',{'head':[372,165,469,259],'torso':[320,290,530,530]}),'side':('v256-side.png','v257-side.png',{'face':[343,168,385,251],'torso':[335,291,480,526]}),'back':('v256-back.png','v257-back.png',{'head':[325,90,514,270],'torso':[294,288,545,552]})}
r={}
for label,(a,b,rois)in pairs.items():
 x=np.array(Image.open(R/a).convert('RGB')).astype(float);y=np.array(Image.open(R/b).convert('RGB')).astype(float);assert x.shape==y.shape;d=abs(x-y);z={}
 for name,(x0,y0,x1,y1)in rois.items():
  q=d[y0:y1,x0:x1];z[name]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 r[label]={'full_rgb_mae':float(d.mean()),'rois':z}
p={'baseline':'V256','candidate':'V257','same_physical_camera_and_samples':True,'full_images_rendered_by_blender':True,'not_aesthetic_score':True,'views':r}
(R/'face-pixel-study-v257.json').write_text(json.dumps(p,indent=2));print(json.dumps(p,indent=2))
