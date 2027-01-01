import json,numpy as np,collections
from pathlib import Path
from PIL import Image
R=Path.cwd();a=json.load(open('side-ridge-rays-before-v261.json'));b=json.load(open('side-ridge-rays-after-v261.json'));old={tuple(r['pixel']):r for r in a['hits']};new={tuple(r['pixel']):r for r in b['hits']};matched=[(old[k],new[k])for k in old.keys()&new.keys() if old[k]['object'].startswith('V52 contoured crest ridge') and new[k]['object']==old[k]['object']]
delta=[float(np.linalg.norm(np.array(y['world_hit'])-np.array(x['world_hit']))*1000)for x,y in matched]
rays={'actual_same_ridge_ray_hits_matched':len(matched),'actual_changed_world_hit_positions_mm':[min(delta),float(np.median(delta)),max(delta)],'before_ridge_hits':{k:v for k,v in a['counts'].items()if k.startswith('V52 contoured crest ridge')},'after_ridge_hits':{k:v for k,v in b['counts'].items()if k.startswith('V52 contoured crest ridge')},'same_grid_and_camera':True}
pairs={'profile':('v260-crown-profile-85mm-16spp.png','v261-crown-profile-85mm-16spp.png',{'side_ridge':[415,110,580,244],'block_stripes':[458,137,558,208],'earcup':[275,245,489,409],'face':[518,340,579,516],'nape':[275,407,445,500]}),'front':('v260-front.png','v261-front.png',{'head':[360,82,480,256],'torso':[320,290,530,530]}),'side':('v260-side.png','v261-side.png',{'head':[320,85,550,270],'torso':[335,291,480,526]}),'back':('v260-back.png','v261-back.png',{'head':[325,90,514,270],'torso':[294,288,545,552]})}
views={}
for label,(i,j,rois) in pairs.items():
 u=np.array(Image.open(R/i).convert('RGB')).astype(float);v=np.array(Image.open(R/j).convert('RGB')).astype(float);assert u.shape==v.shape;d=abs(u-v);m={}
 for k,(x0,y0,x1,y1)in rois.items():
  q=d[y0:y1,x0:x1];m[k]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 views[label]={'full_rgb_mae':float(d.mean()),'rois':m}
out={'baseline':'V260','candidate':'V261','actual_ray_result':rays,'actual_render_pixel_difference':views,'not_aesthetic_score':True};(R/'side-ridge-ray-pixel-study-v261.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
