import json,numpy as np
from PIL import Image
from pathlib import Path
R=Path.cwd();a,b,c=[json.load(open(f))for f in ('nose-rays-v272.json','draft-nose-rays-v273a.json','draft-nose-rays-v273b.json')]
def skin(j,view,reg):
 return {tuple(h['pixel']):np.array(h['world_hit'])for h in j[view]['hits']if h['region']==reg and h['material_index']==1 and h['object']=='Continuous organic body and flexible suit'}
def first(j,view,reg):return {tuple(h['pixel']):h['object']for h in j[view]['hits']if h['region']==reg}
out={}
for view in a:
 rois=a[view]['regions'];records={}
 for r in rois:
  A,B,C=[skin(j,view,r)for j in (a,b,c)]
  ia,ic=first(a,view,r),first(c,view,r);union=ia.keys()|ic.keys();com=A.keys()&C.keys();d=np.linalg.norm([A[k]-C[k]for k in com],axis=1)*1000
  ac=A.keys()&B.keys();da=np.linalg.norm([A[k]-B[k]for k in ac],axis=1)*1000
  records[r]={'A_common_skin_ray_world_difference_median_mm':float(np.median(da))if len(da)else None,'A_common_skin_ray_world_difference_max_mm':float(max(da))if len(da)else None,'A_common_skin_ray_count':len(ac),'baseline_skin_hits':len(A),'A_skin_hits':len(B),'B_skin_hits':len(C),'same_first_object':sum(ia.get(p)==ic.get(p)for p in union),'first_object_sample_count':len(union),'B_common_skin_ray_world_difference_median_mm':float(np.median(d))if len(d)else None,'B_common_skin_ray_world_difference_max_mm':float(max(d))if len(d)else None}
 out[view]=records
# Actual frontmost skin silhouette for each sampled side row.
rows=[]
for y in range(369,436,4):
 vv=[]
 for q in (a,b,c):
  h=[p for p in q['side']['hits']if p['region']=='nose_silhouette'and p['material_index']==1 and p['object']=='Continuous organic body and flexible suit'and p['pixel'][1]==y]
  vv.append(max(h,key=lambda p:p['pixel'][0])if h else None)
 if all(vv):rows.append({'row_y':y,'baseline_right_x':vv[0]['pixel'][0],'A_right_x':vv[1]['pixel'][0],'B_right_x':vv[2]['pixel'][0],'baseline_world_y_mm':vv[0]['world_hit'][1]*1000,'A_world_y_mm':vv[1]['world_hit'][1]*1000,'B_world_y_mm':vv[2]['world_hit'][1]*1000})
out['side_actual_nasal_skin_silhouette']=rows
images={}
for view,files in [('front',('v272-face-frontal-125mm-24spp.png','draft-v273a-front.png','draft-v273b-front.png')),('side',('v272-crown-profile-85mm-16spp.png','draft-v273a-profile.png','draft-v273b-profile.png'))]:
 ims=[np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)for f in files];rec={}
 for r,(x1,y1,x2,y2)in a[view]['regions'].items():
  A,B,C=[im[y1:y2,x1:x2]for im in ims];rec[r]={'baseline_to_A_MAE':float(np.abs(A-B).mean()),'baseline_to_B_MAE':float(np.abs(A-C).mean()),'A_to_B_MAE':float(np.abs(B-C).mean()),'baseline_to_B_pixels_gt16':int((np.abs(A-C).max(2)>16).sum())}
 images[view]=rec
out['actual_selected_variant']=json.load(open('nose-anatomy-study-v273.json'))['candidate'];out['actual_same_camera_pixel_diagnostics']=images;out['scope']='real sampled skin first-hit and visible silhouette; ray depth change at occlusions must not be confused with actual native point displacement; fixed physical camera and lighting'
(R/'nose-ray-pixel-study-v273.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
