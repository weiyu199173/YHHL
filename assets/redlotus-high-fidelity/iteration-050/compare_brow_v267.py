import json,numpy as np
from PIL import Image
a=json.load(open('assembly-fingerprint-v266.json'));b=json.load(open('assembly-fingerprint-v267.json'));x=a['hash_by_object'];y=b['hash_by_object'];common=set(x)&set(y);assert len(common)==1522 and all(x[n]==y[n]for n in common)
assert set(x)-set(y)=={'V250 balanced surface-rooted brow L','V250 balanced surface-rooted brow R'}
assert set(y)-set(x)=={'V267 natural groomed brow L','V267 natural groomed brow R'} and a['actual_body_keys']==b['actual_body_keys']==47
json.dump({'other_unchanged_independent_objects':len(common),'original_two_brow_groups_archived_exactly':True,'candidate_new_visible_brow_groups':2,'all_47_face_keys_preserved':True},open('assembly-comparison-v267.json','w'),indent=2)
def cmp(a,b,regions):
 A=np.asarray(Image.open(a).convert('RGB'),dtype=np.int16);B=np.asarray(Image.open(b).convert('RGB'),dtype=np.int16);assert A.shape==B.shape;out={}
 for n,(x1,y1,x2,y2)in regions.items():
  x=A[y1:y2,x1:x2];y=B[y1:y2,x1:x2];d=np.abs(x-y)
  out[n]={'mae':float(d.mean()),'pixels_max_channel_delta_gt_16':int((d.max(2)>16).sum()),'pixels_mean_rgb_lt_80_before':int((x.mean(2)<80).sum()),'pixels_mean_rgb_lt_80_after':int((y.mean(2)<80).sum()),'bounds_px':[x1,y1,x2,y2]}
 return out
def count(ver):
 R=json.load(open(f'brow-eye-rays-v{ver}.json'))['counts'];name='V250 balanced surface-rooted brow ' if ver==266 else 'V267 natural groomed brow '
 return {'L':R['left_brow'].get(name+'L',0),'R':R['right_brow'].get(name+'R',0),'eye_L_cornea':R['left_eye'].get('V244 native isolated L outer cornea',0),'eye_R_cornea':R['right_eye'].get('V244 native isolated R outer cornea',0)}
regions={'left_brow':(155,130,360,215),'right_brow':(590,130,935,218),'left_eye_control':(195,243,331,309),'right_eye_control':(620,243,788,309),'central_forehead_control':(440,40,520,125)}
res={'actual_ray_hits_before':count(266),'actual_ray_hits_after':count(267),'same_240mm_24spp_eye_detail':cmp('v266-eye-detail-240mm-24spp.png','v267-eye-detail-240mm-24spp.png',regions),'draft_A_detail_vs_final_B':cmp('draft-v267a-eye-detail.png','v267-eye-detail-240mm-24spp.png',regions),'same_125mm_24spp_front':cmp('v266-face-frontal-125mm-24spp.png','v267-face-frontal-125mm-24spp.png',{'left_brow':(210,405,345,446),'right_brow':(435,405,590,446),'cheek_control':(205,510,350,660),'lips_control':(326,668,454,724)}),'note':'image dark-pixel counts include possible hair/wire/shadow; separate actual ray hits show brow geometry coverage'}
json.dump(res,open('brow-ray-pixel-study-v267.json','w'),indent=2);print(json.dumps(res,indent=2))
