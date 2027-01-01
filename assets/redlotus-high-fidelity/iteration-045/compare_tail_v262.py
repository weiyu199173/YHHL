import json, numpy as np
from PIL import Image
from pathlib import Path
p=Path.cwd()
a=json.load(open('assembly-fingerprint-v261.json'));b=json.load(open('assembly-fingerprint-v262.json'));x=a['hash_by_object'];y=b['hash_by_object'];assert set(x)==set(y)
changed={n for n in x if x[n]!=y[n]}
details=json.load(open('ponytail-volume-study-v262.json'));expected={o['object'] for o in details['actual_changed_objects']};assert changed==expected
assert a['actual_body_keys']==b['actual_body_keys']==46
json.dump({'old_unchanged_objects':len(x)-len(changed),'changed_objects_exactly_expected':len(changed),'unchanged_face_shape_keys':46,'actual_changed_object_names':sorted(changed)},open('assembly-comparison-v262.json','w'),indent=2)
d1=json.load(open('tail-rays-v261.json'));d2=json.load(open('tail-rays-v262.json'));hit1={tuple(r['pixel']):r for r in d1['hits']};hit2={tuple(r['pixel']):r for r in d2['hits']}
matched=[k for k in hit1.keys()&hit2.keys() if hit1[k]['object']==hit2[k]['object'] and hit1[k]['object'] in changed]
dist=[1000*np.linalg.norm(np.array(hit1[k]['world_hit'])-np.array(hit2[k]['world_hit'])) for k in matched]
def compare(a,b,regions):
 a=np.asarray(Image.open(a).convert('RGB'),dtype=np.int16);b=np.asarray(Image.open(b).convert('RGB'),dtype=np.int16);assert a.shape==b.shape
 d=np.abs(a-b);out={}
 for name,(x1,y1,x2,y2) in regions.items():
  z=d[y1:y2,x1:x2];out[name]={'mae':float(z.mean()),'pixels_max_channel_delta_gt_16':int((z.max(axis=2)>16).sum()),'bounds_px':[x1,y1,x2,y2]}
 return out
result={'actual_baseline_target_ray_hits':sum(v for k,v in d1['counts'].items() if k in changed),'actual_candidate_target_ray_hits':sum(v for k,v in d2['counts'].items() if k in changed),'matching_target_ray_samples':len(dist),'matched_world_hit_movement_mm_percentiles':np.percentile(dist,[0,25,50,75,100]).tolist(),'same_24spp_85mm_back_pixel_comparison':compare('v261-tail-back-85mm-24spp.png','v262-tail-back-85mm-24spp.png',{'tail':(240,130,545,740),'upper_tail':(268,180,512,450),'lower_tail':(300,500,490,733),'earcup_control':(167,218,230,335),'shoulder_control':(40,560,150,665)}),'same_16spp_85mm_side_pixel_comparison':compare('v261-crown-profile-85mm-16spp.png','v262-crown-profile-85mm-16spp.png',{'tail':(25,173,258,742),'face_control':(492,302,570,545),'earcup_control':(280,245,456,425)})}
json.dump(result,open('tail-rays-pixel-study-v262.json','w'),indent=2);print(json.dumps(result,indent=2))
