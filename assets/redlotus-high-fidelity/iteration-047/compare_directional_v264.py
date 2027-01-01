import json,numpy as np
from PIL import Image
a=json.load(open('assembly-fingerprint-v263.json'));b=json.load(open('assembly-fingerprint-v264.json'));x=a['hash_by_object'];y=b['hash_by_object'];assert set(x)==set(y)
changed={n for n in x if x[n]!=y[n]};expected={o['object']for o in json.load(open('directional-surface-study-v264.json'))['actual_target_meshes']};assert changed==expected
assert a['actual_body_keys']==b['actual_body_keys']==46
json.dump({'other_unchanged_independent_fingerprints':len(x)-len(changed),'changed_objects_exactly_expected':len(changed),'unchanged_face_shape_keys':46,'actual_changed_object_names':sorted(changed),'note':'changed material fingerprints; native geometry exact in separate verify_directional_native proof'},open('assembly-comparison-v264.json','w'),indent=2)
p=json.load(open('tail-rays-v263.json'));q=json.load(open('tail-rays-v264.json'))
r1={tuple(r['pixel']):r for r in p['hits']};r2={tuple(r['pixel']):r for r in q['hits']}
assert set(r1)==set(r2)
mismatch=[k for k in r1 if r1[k]['object']!=r2[k]['object']]
dist=[1000*np.linalg.norm(np.array(r1[k]['world_hit'])-np.array(r2[k]['world_hit']))for k in r1]
assert not mismatch and max(dist)<.001
def compare(a,b,regions):
 a=np.asarray(Image.open(a).convert('RGB'),dtype=np.int16);b=np.asarray(Image.open(b).convert('RGB'),dtype=np.int16);assert a.shape==b.shape
 out={}
 for n,(x1,y1,x2,y2) in regions.items():
  A=a[y1:y2,x1:x2];B=b[y1:y2,x1:x2];d=np.abs(A-B)
  out[n]={'mae':float(d.mean()),'pixels_max_channel_delta_gt_16':int((d.max(axis=2)>16).sum()),'mean_rgb_gt_70_pixels_before':int((A.mean(2)>70).sum()),'mean_rgb_gt_70_pixels_after':int((B.mean(2)>70).sum()),'bounds_px':[x1,y1,x2,y2]}
 return out
out={'actual_same_ray_hit_object_and_position_count':len(dist),'max_world_hit_movement_mm':float(max(dist)),'targeted_mesh_hits':sum(v for k,v in p['counts'].items()if k in expected),'same_85mm_24spp_back':compare('v263-tail-back-85mm-24spp.png','v264-tail-back-85mm-24spp.png',{'right_cap':(428,148,491,310),'left_cap':(290,150,350,300),'left_strip':(326,425,379,560),'right_strip':(447,435,520,550),'tail':(240,130,545,740),'earcup_control':(167,218,230,335)}),'same_85mm_16spp_side':compare('v263-crown-profile-85mm-16spp.png','v264-crown-profile-85mm-16spp.png',{'crest':(416,110,579,245),'tail':(25,173,258,742),'face_control':(492,302,570,545),'earcup_control':(280,245,456,425)}),'note':'RGB threshold comparative metric, not specular pass or fidelity guarantee'}
json.dump(out,open('directional-ray-pixel-study-v264.json','w'),indent=2);print(json.dumps(out,indent=2))
