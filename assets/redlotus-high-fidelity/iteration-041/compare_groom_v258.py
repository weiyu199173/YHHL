import json,collections
from PIL import Image
from pathlib import Path
import numpy as np
R=Path.cwd()
a=json.load(open(R/'visible-crown-rays-v258.json'));b=json.load(open(R/'visible-crown-rays-after-v258.json'));names={q['new_curve_object']:q['source'] for q in json.load(open(R/'surface-groom-study-v258.json'))['sources']}
old={tuple(r['pixel']):r for r in a['hits']};h=[r for r in b['hits'] if r['object'] in names]
counts=collections.Counter(r['object']for r in h)
prior=collections.Counter(old.get(tuple(r['pixel']),{}).get('object','no hit')for r in h)
m={'prior_mesh_hit_counts':{v:a['counts'][v]for v in names.values()},'actual_new_microbundle_hits':len(h),'new_visible_curve_families':len(counts),'actual_new_hits_per_family':dict(counts),'previous_hit_objects_at_same_pixels':dict(prior),'same_ray_camera_grid':True}
views={}
pairs={'portrait':('v257-reference-light-103mm-20spp.png','v258-reference-light-103mm-20spp.png',{'crest_sweep':[220,0,500,145],'left_temple':[220,110,310,265],'right_temple':[490,100,570,255],'forehead_control':[350,170,460,235],'mouth_control':[330,397,443,480],'collar_control':[268,540,512,745]}),'front':('v257-front.png','v258-front.png',{'head':[360,90,480,256],'torso':[320,290,530,530]}),'side':('v257-side.png','v258-side.png',{'head':[320,85,550,270],'torso':[335,291,480,526]}),'back':('v257-back.png','v258-back.png',{'head':[325,90,514,270],'torso':[294,288,545,552]})}
for label,(i,j,rois) in pairs.items():
 x=np.array(Image.open(R/i).convert('RGB')).astype(float);y=np.array(Image.open(R/j).convert('RGB')).astype(float);d=abs(x-y);assert x.shape==y.shape;z={}
 for name,(x0,y0,x1,y1) in rois.items():
  q=d[y0:y1,x0:x1];z[name]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 views[label]={'full_rgb_mae':float(d.mean()),'rois':z}
p={'baseline':'V257','candidate':'V258','actual_ray_results':m,'actual_render_pixel_difference':views,'not_aesthetic_score':True}
(R/'groom-visibility-pixel-study-v258.json').write_text(json.dumps(p,indent=2));print(json.dumps(p,indent=2))
