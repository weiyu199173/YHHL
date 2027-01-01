import json,numpy as np,collections
from PIL import Image
from pathlib import Path
R=Path.cwd();paths=['brow-rays-v275.json','draft-brow-rays-v276a.json','draft-brow-rays-v276b.json','brow-rays-v276.json'];J=[json.load(open(f))for f in paths]
result={'selected_variant':json.load(open('brow-build-v276.json'))['variant'],'ray_scope':'fixed camera actual geometric first-hit; does not represent all alpha/indirect illumination','views':{}}
for view in J[0]:
 d={}
 for region in J[0][view]['regions']:
  V=[{(q[1],q[2]):q for q in j[view]['hits']if q[0]==region}for j in J]
  def cat(o):return 'native_brow_L' if o=='V267 natural groomed brow L'else 'native_brow_R'if o=='V267 natural groomed brow R'else 'body_skin'if o=='Continuous organic body and flexible suit'else 'other'
  c=[dict(collections.Counter(cat(q[3])for q in v.values()))for v in V]
  same=V[0].keys()&V[-1].keys();ident=[k for k in same if V[0][k][3]==V[-1][k][3]]
  dif=np.array([np.linalg.norm(np.array(V[0][k][4:])-np.array(V[-1][k][4:]))*1000 for k in ident])
  d[region]={'geometric_counts_baseline_A_B_final':c,'shared_first_hit_pixels':len(same),'same_first_object':len(ident),'max_same_object_hit_world_difference_mm':float(dif.max())if len(dif)else None}
 result['views'][view]=d
ims=[np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)for f in ['v275-eye-macro-125mm-64spp.png','draft-v276a-eye-macro.png','draft-v276b-eye-macro.png','v276-eye-macro-125mm-64spp.png']]
assert all(i.shape==ims[0].shape for i in ims)
pix={}
for k,(x1,y1,x2,y2)in {'L_tail':(18,14,103,112),'L_core':(103,14,243,112),'L_head':(243,14,333,112),'R_head':(463,14,553,112),'R_core':(553,14,693,112),'R_tail':(693,14,788,112),'lower_left_control':(55,158,329,225),'lower_right_control':(470,158,749,225),'nose_between':(335,110,456,230)}.items():
 a,b,c,d=[i[y1:y2,x1:x2]for i in ims];pix[k]={'baseline_to_A_B_final_MAE':[float(np.abs(a-i).mean())for i in (b,c,d)],'baseline_to_final_gt16':int((np.abs(a-d).max(2)>16).sum())}
result['actual_same_macro_pixel_diagnostics']=pix
(R/'brow-ray-pixel-study-v276.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
