import json,numpy as np,collections
from pathlib import Path
from PIL import Image
R=Path.cwd();a,b=[json.load(open(f'front-hair-rays-v{v}.json'))for v in (270,271)]
def stats(j,r):
 c=j['counts'][r];return {'support_mesh_hits':sum(n for k,n in c.items()if k.startswith('V67 actual outer crest')),'individual_original_fiber_hits':sum(n for k,n in c.items()if k.startswith('V67 individual front')),'total_hits':sum(c.values()),'body_hits':c.get('Continuous organic body and flexible suit',0)}
def identity(r):
 u={tuple(h['pixel']):h['object']for h in a['hits']if h['region']==r};v={tuple(h['pixel']):h['object']for h in b['hits']if h['region']==r};return {'same':sum(u.get(p)==v.get(p)for p in u.keys()|v.keys()),'total':len(u.keys()|v.keys())}
ims=[np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)for f in ('v270-face-frontal-125mm-24spp.png','draft-v271a-front.png','v271-face-frontal-125mm-24spp.png')]
pix={}
for r,(x1,y1,x2,y2)in a['regions'].items():
 A,B,C=[im[y1:y2,x1:x2]for im in ims];pix[r]={'baseline_to_A_MAE':float(np.abs(A-B).mean()),'baseline_to_final_MAE':float(np.abs(A-C).mean()),'A_to_final_MAE':float(np.abs(B-C).mean()),'baseline_to_final_pixels_gt16':int((np.abs(A-C).max(2)>16).sum())}
# Same geometric A/B ray points, exact same physical rendering and small ROI.
pts=[h['pixel']for h in b['hits']if h['region']=='visible_top_ribbon'and h['object'].startswith('V67 individual front')and 325<=h['pixel'][0]<=482 and 108<=h['pixel'][1]<=185]
lum=[]
for im in ims[1:]:
 Y=np.array([im[y,x]@[.2126,.7152,.0722]for x,y in pts])
 lum.append({'actual_sampled_fiber_hits':len(Y),'median_luminance':float(np.median(Y)),'p90_luminance':float(np.quantile(Y,.9)),'bright_gt95':int((Y>95).sum())})
out={'actual_first_hit_ray_comparison':{r:{'before':stats(a,r),'after':stats(b,r),'identity':identity(r)}for r in a['regions']},'actual_same_camera_pixel_ROI':pix,'same_329_actual_exposed_original_fiber_ray_luminance':{'A':lum[0],'B':lum[1]},'scope':'actual same-camera first ray hits and pixel luminance at identified exposed native strands; not a biological or final visual claim'}
(R/'rounded-v67-ray-pixel-v271.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
