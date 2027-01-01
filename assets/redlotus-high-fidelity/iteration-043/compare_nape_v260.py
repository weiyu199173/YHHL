import json,collections,numpy as np
from pathlib import Path
from PIL import Image
R=Path.cwd();a=json.load(open('neck-rays-before-v260.json'));b=json.load(open('neck-rays-after-v260.json'));old={tuple(r['pixel']):r for r in a['hits']};new=[r for r in b['hits']if r['object'].startswith('V260 ')];p=collections.Counter(old.get(tuple(r['pixel']),{}).get('object','no hit')for r in new)
rays={'actual_new_cuff_or_hem_hits':len(new),'actual_new_hits_per_object':dict(collections.Counter(r['object']for r in new)),'actual_prior_hit_objects':dict(p),'same_grid_and_camera':True}
pairs={'profile':('v259-crown-profile-85mm-16spp.png','v260-crown-profile-85mm-16spp.png',{'nape_patch':[275,407,445,500],'side_jaw':[415,410,540,520],'earcup_control':[275,245,489,409],'shoulder_control':[170,624,480,820],'front_face':[518,340,579,516]}),'front':('v259-front.png','v260-front.png',{'head':[360,82,480,256],'torso':[320,290,530,530]}),'side':('v259-side.png','v260-side.png',{'neck':[350,228,450,283],'torso':[335,291,480,526]}),'back':('v259-back.png','v260-back.png',{'head':[325,90,514,270],'torso':[294,288,545,552]})}
views={}
for label,(i,j,rois) in pairs.items():
 x=np.array(Image.open(R/i).convert('RGB')).astype(float);y=np.array(Image.open(R/j).convert('RGB')).astype(float);assert x.shape==y.shape;d=abs(x-y);m={}
 for k,(x0,y0,x1,y1)in rois.items():
  q=d[y0:y1,x0:x1];m[k]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 views[label]={'full_rgb_mae':float(d.mean()),'rois':m}
out={'baseline':'V259','candidate':'V260','actual_ray_result':rays,'actual_render_pixel_difference':views,'not_aesthetic_score':True};(R/'nape-visibility-pixel-study-v260.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
