import json,collections,numpy as np
from PIL import Image
from pathlib import Path
R=Path.cwd();a=json.load(open('crown-rays-v268.json'));b=json.load(open('crown-rays-v269.json'))
# actual first ray hit on hair in image columns, not rendered-image silhouette guessed from threshold.
def top(j):
 names=set(j['actual_hair_objects']);cols={}
 for h in j['hits']:
  if h['region']!='upper_crown' or h['object']not in names:continue
  x,y=h['pixel'];cols[x]=min(y,cols.get(x,960))
 return cols
A,B=top(a),top(b);xs=sorted(set(A)&set(B));front=[x for x in xs if x>=535];mid=[x for x in xs if 445<=x<=525]
def summary(xs):return {'sample_columns':len(xs),'before_y_px':float(np.mean([A[x]for x in xs])),'after_y_px':float(np.mean([B[x]for x in xs])),'after_minus_before_px':float(np.mean([B[x]-A[x]for x in xs]))}
# some frontmost columns may no longer intersect top ROI, count separately.
# actual ray count categories and control first-hit identity.
def cat(reg,j):
 c=j['counts'][reg]
 return {'all_hits':sum(c.values()),'V52_ridge_hits':sum(v for k,v in c.items()if k.startswith('V52 contoured crest ridge')),'native_hair_hits':sum(v for k,v in c.items()if k in j['actual_hair_objects'])}
def control(reg):
 old={(tuple(h['pixel'])):h['object']for h in a['hits']if h['region']==reg};new={(tuple(h['pixel'])):h['object']for h in b['hits']if h['region']==reg};return {'identical_first_hit':sum(old.get(p)==new.get(p)for p in old.keys()|new.keys()),'total':len(old.keys()|new.keys())}
im=[np.asarray(Image.open(f'v{v}-crown-profile-85mm-16spp.png').convert('RGB'),dtype=np.float32)for v in (268,269)]
pix={}
for tag,(x1,y1,x2,y2)in {'crown_high':(405,99,585,162),'visible_side_crest':(430,146,570,215),'forehead_fringe':(535,137,599,277),'control_ear':(275,265,438,400),'control_cheek':(502,391,545,474)}.items():
 d=np.abs(im[0][y1:y2,x1:x2]-im[1][y1:y2,x1:x2]);pix[tag]={'MAE':float(d.mean()),'pixels_maxdelta_gt16':int((d.max(2)>16).sum())}
out={'actual_same_85mm_top_ray_comparison':{'front':summary(front),'mid':summary(mid),'columns_before_not_after_in_ROI':sorted(set(A)-set(B)),'columns_before':A,'columns_after':B},'actual_ray_counts':{reg:{'before':cat(reg,a),'after':cat(reg,b)}for reg in ('upper_crown','flat_side','front_curve')},'control_rays':{reg:control(reg)for reg in ('control_face','control_ear')},'actual_same_camera_pixel_statistics':pix,'scope':'real first-hit sampling at 3px increments and real rendered differences; camera pose/lighting frozen, no reference pixels used'}
(R/'crown-ray-pixel-v269.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
