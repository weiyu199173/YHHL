"""Fixed camera A/B comparison using true sampled world hits and native interpolated
V274 masks. Pixel luminance and chroma are measured, not claimed aesthetic scores."""
import json,numpy as np
from PIL import Image
from pathlib import Path
R=Path.cwd();a,b,c,f=[json.load(open(x))for x in ('lip-rays-v273.json','draft-lip-rays-v274a.json','draft-lip-rays-v274b.json','lip-rays-v274.json')]
attr='V274 native upper lower vermilion optical weights'
out={'variant_selected':json.load(open('lip-material-study-v274.json'))['variant'],'same_camera':{}}
def pix(j,view):return {tuple(r['pixel']):r for r in j[view]['hits']}
def mask(r):return np.array(r.get('weights',{}).get(attr,[0,0,0,1]))[:3]
for view,files in [('front',('v273-face-frontal-125mm-24spp.png','draft-v274a-front.png','draft-v274b-front.png','v274-face-frontal-125mm-24spp.png')),('side',('v273-crown-profile-85mm-16spp.png','draft-v274a-profile.png','draft-v274b-profile.png','v274-crown-profile-85mm-16spp.png'))]:
 ims=[np.asarray(Image.open(n).convert('RGB'),dtype=np.float32)for n in files];A,B,C,F=[pix(j,view)for j in (a,b,c,f)]
 assert set(A)==set(B)==set(C)==set(F)
 assert all(A[k]['object']==B[k]['object']==C[k]['object']==F[k]['object'] and A[k]['material_index']==B[k]['material_index']==C[k]['material_index']==F[k]['material_index'] for k in A)
 d=max(np.linalg.norm(np.array(A[k]['world_hit'])-np.array(F[k]['world_hit']))*1000 for k in A);assert d<.004,d
 assert all(np.array_equal(mask(B[k]),mask(C[k])) and np.array_equal(mask(B[k]),mask(F[k])) for k in B)
 zones={n:[] for n in ('upper_core','lower_core','lower_center','mask_support','outside_mask_lip_region','nose_control','eye_control','cheek_control')}
 for k,r in F.items():
  w=mask(r)
  if r['region']=='lip'and r['material_index']==1:
   if w[0]>.35:zones['upper_core'].append(k)
   if w[1]>.35:zones['lower_core'].append(k)
   if w[2]>.35:zones['lower_center'].append(k)
   if w.max()>.02:zones['mask_support'].append(k)
   if w.max()<1e-6:zones['outside_mask_lip_region'].append(k)
  elif r['region'] in zones:zones[r['region']].append(k)
 rec={'paired_first_hit_count':len(A),'all_hit_identity_equal':True,'max_world_hit_difference_mm':float(d),'regions':{}}
 for name,px in zones.items():
  if not px:continue
  x,y=np.array(px).T;I=np.array([j[y,x]for j in ims]);L=I@np.array([.2126,.7152,.0722]);base=I[0]
  rec['regions'][name]={'actual_ray_pixels':len(px),'median_RGB_baseline_A_B_final':np.median(I,axis=1).tolist(),'median_luma_baseline_A_B_final':np.median(L,axis=1).tolist(),'median_red_minus_green_baseline_A_B_final':np.median(I[:,:,0]-I[:,:,1],axis=1).tolist(),'MAE_baseline_to_A_B_final':[float(np.abs(base-I[i]).mean())for i in (1,2,3)],'pixels_delta_gt16_final':int((np.abs(base-I[3]).max(1)>16).sum())}
 out['same_camera'][view]=rec
(R/'lip-ray-pixel-study-v274.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
