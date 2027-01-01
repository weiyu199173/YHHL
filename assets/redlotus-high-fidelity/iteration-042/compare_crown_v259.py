"""Actual same-camera ray and true full render differential, no artistic metrics."""
from pathlib import Path
from PIL import Image
import numpy as np,json,collections
R=Path.cwd()
a=json.load(open(R/'crown-apex-rays-before-v259.json'));b=json.load(open(R/'crown-apex-rays-after-v259.json'))
hair={d['name']for d in json.load(open(R/'hair-inventory-v258.json'))};hair.update(q['new_curve_object']for q in json.load(open(R/'surface-groom-study-v258.json'))['sources'])
def stats(t):
 q=[r for r in t['hits'] if r['object'] in hair];return {'hair_surface_ray_hits':len(q),'topmost_hair_pixel_y':min(r['pixel'][1]for r in q),'max_world_hit_height_mm':max(r['world_hit'][2]for r in q)*1000,'highest_hair_hits':sorted(q,key=lambda x:-x['world_hit'][2])[:10],'hit_counts':dict(collections.Counter(r['object']for r in q))}
r0=stats(a);r1=stats(b)
pairs={'portrait':('v258-crown-wide-85mm-16spp.png','v259-crown-wide-85mm-16spp.png',{'crown_apex':[240,48,540,190],'hairline':[240,165,540,260],'eyes_control':[285,285,497,366],'mouth_control':[333,410,449,482],'collar_control':[265,552,513,739]}),'front':('v258-front.png','v259-front.png',{'head':[360,82,480,256],'torso':[320,290,530,530]}),'side':('v258-side.png','v259-side.png',{'head':[320,85,550,270],'torso':[335,291,480,526]}),'back':('v258-back.png','v259-back.png',{'head':[325,90,514,270],'torso':[294,288,545,552]})}
views={}
for label,(i,j,rois) in pairs.items():
 x=np.array(Image.open(R/i).convert('RGB')).astype(float);y=np.array(Image.open(R/j).convert('RGB')).astype(float);assert x.shape==y.shape;d=abs(x-y);m={}
 for k,(x0,y0,x1,y1)in rois.items():
  q=d[y0:y1,x0:x1];m[k]={'roi_xyxy':[x0,y0,x1,y1],'mae_rgb':float(q.mean()),'pixels_max_channel_diff_gt16':int((q.max(2)>16).sum())}
 views[label]={'full_rgb_mae':float(d.mean()),'rois':m}
out={'baseline':'V258','candidate':'V259','same_actual_camera_and_render_settings':True,'before_ray_stats':r0,'after_ray_stats':r1,'actual_render_pixel_difference':views,'not_aesthetic_score':True}
(R/'crown-ray-pixel-study-v259.json').write_text(json.dumps(out,indent=2));print(json.dumps({'before':[r0['topmost_hair_pixel_y'],r0['max_world_hit_height_mm']],'after':[r1['topmost_hair_pixel_y'],r1['max_world_hit_height_mm']],'views':views},indent=2))
