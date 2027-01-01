import json,collections,numpy as np
from PIL import Image
from pathlib import Path
R=Path.cwd();a,b=[json.load(open(f'front-hair-rays-v{v}.json'))for v in (269,270)]
def stats(j,r):
 c=j['counts'][r];return {'V67_ribbon_hits':sum(v for k,v in c.items()if k.startswith('V67 actual outer crest')),'V67_original_fiber_hits':sum(v for k,v in c.items()if k.startswith('V67 individual front')),'all_hit_count':sum(c.values()),'body_hits':c.get('Continuous organic body and flexible suit',0)}
def identity(reg):
 u={tuple(h['pixel']):h['object']for h in a['hits']if h['region']==reg};v={tuple(h['pixel']):h['object']for h in b['hits']if h['region']==reg};return {'same':sum(u.get(p)==v.get(p)for p in u.keys()|v.keys()),'total':len(u.keys()|v.keys())}
ims=[np.asarray(Image.open(R/p).convert('RGB'),dtype=np.float32)for p in ('v269-face-frontal-125mm-24spp.png','draft-v270a-front.png','draft-v270b-front.png','v270-face-frontal-125mm-24spp.png')]
pixel={}
for r,(x1,y1,x2,y2)in a['regions'].items():
 A,B,C,D=[x[y1:y2,x1:x2]for x in ims];pixel[r]={'before_to_A_MAE':float(np.abs(A-B).mean()),'before_to_B_MAE':float(np.abs(A-C).mean()),'before_to_final_MAE':float(np.abs(A-D).mean()),'B_to_final_MAE':float(np.abs(C-D).mean()),'before_to_final_pixels_maxdelta_gt16':int((np.abs(A-D).max(2)>16).sum())}
z={'actual_ray_counts':{r:{'before':stats(a,r),'after':stats(b,r),'first_hit_identity':identity(r)}for r in a['regions']},'actual_same_camera_pixel_statistics':pixel,'scope':'actual camera ray first hits and same camera render ROIs, not visual acceptance'}
(R/'v67-ray-pixel-v270.json').write_text(json.dumps(z,indent=2));print(json.dumps(z,indent=2))
