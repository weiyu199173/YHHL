import json,numpy as np
from PIL import Image
a=json.load(open('assembly-fingerprint-v265.json'));b=json.load(open('assembly-fingerprint-v266.json'));assert a['hash_by_object']==b['hash_by_object'] and a['actual_body_keys']==b['actual_body_keys']==47
json.dump({'unchanged_other_independent_objects':len(a['hash_by_object']),'all_47_native_face_keys_unchanged':True,'actual_fingerprints_identical':True},open('assembly-comparison-v266.json','w'),indent=2)
def rgb(f):return np.asarray(Image.open(f).convert('RGB'),dtype=np.int16)
A=rgb('v265-actual-basecolor-atlas-emission.png');B=rgb('v265-actual-basecolor-shader-emission.png');C=rgb('v266-actual-basecolor-shader-emission.png');D=rgb('draft-v266a-actual-basecolor-shader-emission.png')
regions={'forehead_control':(340,290,440,375),'left_cheek':(210,525,305,610),'right_cheek':(480,525,565,610),'lower_cheek':(245,605,310,670),'left_orbital':(220,445,251,470),'right_orbital':(525,445,555,470),'left_under_eye':(255,485,330,518),'right_under_eye':(450,485,525,518),'nose_control':(368,515,410,595),'lip':(350,680,435,712),'chin_control':(350,730,430,755)}
diagnostic={}
for n,(x1,y1,x2,y2) in regions.items():
 box=lambda q:q[y1:y2,x1:x2];med=lambda q:np.median(box(q),axis=(0,1)).tolist()
 diagnostic[n]={'bounds_px':[x1,y1,x2,y2],'source_cc0_atlas_rgb_median':med(A),'baseline_actual_shader_rgb_median':med(B),'rejected_draft_A_rgb_median':med(D),'candidate_actual_shader_rgb_median':med(C),'actual_rgb_mae':float(np.abs(box(C)-box(B)).mean())}
def compare(a,b,regions):
 A=rgb(a);B=rgb(b);assert A.shape==B.shape;out={}
 for n,(x1,y1,x2,y2)in regions.items():
  d=np.abs(A[y1:y2,x1:x2]-B[y1:y2,x1:x2]);out[n]={'mae':float(d.mean()),'pixels_max_channel_delta_gt_16':int((d.max(2)>16).sum()),'bounds_px':[x1,y1,x2,y2]}
 return out
res={'actual_emission_basecolor_diagnostic':diagnostic,'draft_A_rejected_reason':'lip too light/warm; B restores richer lip hue while retaining cheek correction','actual_same_125mm_24spp_front':compare('v265-face-frontal-125mm-24spp.png','v266-face-frontal-125mm-24spp.png',{'left_cheek':(205,490,350,660),'right_cheek':(430,490,575,660),'nose_control':(360,505,418,643),'eyes':(240,450,545,498),'lip':(326,668,454,724),'earcup_control':(87,450,145,575)}),'actual_same_85mm_16spp_side':compare('v265-crown-profile-85mm-16spp.png','v266-crown-profile-85mm-16spp.png',{'cheek':(442,355,565,490),'nose':(548,340,575,433),'earcup':(280,255,433,409)})}
json.dump(res,open('complexion-pixel-study-v266.json','w'),indent=2);print(json.dumps(res,indent=2))
