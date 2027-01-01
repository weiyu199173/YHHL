import json,numpy as np
from PIL import Image
a=json.load(open('assembly-fingerprint-v264.json'));b=json.load(open('assembly-fingerprint-v265.json'))
assert a['hash_by_object']==b['hash_by_object'] and a['actual_body_keys']==46 and b['actual_body_keys']==47
json.dump({'unchanged_other_independent_objects':len(a['hash_by_object']),'old_face_keys':46,'new_face_keys':47,'actual_fingerprints_identical':True},open('assembly-comparison-v265.json','w'),indent=2)
def compare(a,b,regions):
 A=np.asarray(Image.open(a).convert('RGB'),dtype=np.int16);B=np.asarray(Image.open(b).convert('RGB'),dtype=np.int16);assert A.shape==B.shape
 out={}
 for n,(x1,y1,x2,y2) in regions.items():
  d=np.abs(A[y1:y2,x1:x2]-B[y1:y2,x1:x2])
  out[n]={'mae':float(d.mean()),'pixels_max_channel_delta_gt_16':int((d.max(2)>16).sum()),'bounds_px':[x1,y1,x2,y2]}
 return out
res={'same_125mm_24spp_front':compare('v264-face-frontal-125mm-24spp.png','v265-face-frontal-125mm-24spp.png',{'left_cheek':(205,490,350,660),'right_cheek':(430,490,575,660),'nose_control':(360,505,418,643),'eyes_control':(240,450,545,498),'lip_control':(326,668,454,724),'earcup_control':(87,450,145,575)}),'same_85mm_16spp_side':compare('v264-crown-profile-85mm-16spp.png','v265-crown-profile-85mm-16spp.png',{'cheek':(442,355,565,490),'nose':(548,340,575,433),'earcup':(280,255,433,409)})}
json.dump(res,open('midface-pixel-study-v265.json','w'),indent=2);print(json.dumps(res,indent=2))
