import json,numpy as np,collections
from PIL import Image
from pathlib import Path
R=Path.cwd();paths=['lower-lash-rays-v274.json','draft-lower-lash-rays-v275a.json','draft-lower-lash-rays-v275b.json','draft-lower-lash-rays-v275c.json','lower-lash-rays-v275.json'];J=[json.load(open(f))for f in paths]
result={'selected_variant':json.load(open('lower-lash-build-v275.json'))['variant'],'ray_scope':'geometric first-hit (not alpha-composited visibility), paired fixed-camera sample coordinates','views':{}}
for view in J[0]:
 d={}
 for region in J[0][view]['regions']:
  V=[{(q[1],q[2]):q for q in j[view]['hits']if q[0]==region}for j in J]
  def cat(o):return 'old_alpha_cards' if o=='Independent lashes'else 'new_lower_fibers'if o.startswith('V275 ')and 'lower fibers'in o else 'prior_upper_fibers'if o.startswith('V250 ')else 'eye_globe_cornea'if o.startswith('V244 native isolated')else 'body_skin'if o=='Continuous organic body and flexible suit'else 'other'
  c=[dict(collections.Counter(cat(q[3])for q in v.values()))for v in V]
  same=V[0].keys()&V[-1].keys();ident=[k for k in same if V[0][k][3]==V[-1][k][3]]
  dif=np.array([np.linalg.norm(np.array(V[0][k][4:])-np.array(V[-1][k][4:]))*1000 for k in ident])
  d[region]={'geometric_counts_baseline_A_B_C_final':c,'shared_first_hit_pixels':len(same),'same_first_object':len(ident),'max_same_object_hit_world_difference_mm':float(dif.max())if len(dif)else None}
 result['views'][view]=d
ims=[np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)for f in ['v274-eye-macro-125mm-64spp.png','draft-v275a-eye-macro.png','draft-v275b-eye-macro.png','draft-v275c-eye-macro.png','v275-eye-macro-125mm-64spp.png']]
assert all(i.shape==ims[0].shape for i in ims)
pix={}
for k,(x1,y1,x2,y2)in {'lower_left':(55,157,329,225),'lower_right':(470,157,749,225),'upper_left':(55,109,329,151),'upper_right':(470,109,749,151),'nose_between':(335,110,456,230),'brow_left':(54,22,330,100),'brow_right':(470,22,749,100)}.items():
 a,b,c,d,e=[i[y1:y2,x1:x2]for i in ims];pix[k]={'baseline_to_A_B_C_final_MAE':[float(np.abs(a-i).mean())for i in (b,c,d,e)],'baseline_to_final_gt16':int((np.abs(a-e).max(2)>16).sum())}
result['actual_same_macro_pixel_diagnostics']=pix
(R/'lower-lash-ray-pixel-study-v275.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
