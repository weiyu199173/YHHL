import json
from pathlib import Path
from PIL import Image
import numpy as np
R=Path.cwd();o={'method':'fixed ROIs in same actual camera/lighting, descriptive render pixels only; not aesthetic scores or private reference comparisons; jaw ROIs selected post hoc after V228/V229 comparison','macros':{},'profiles':{}}
for v in [224,225,226,227,228,229]:
 a=np.asarray(Image.open(R/f'v{v}-macro-165mm-24spp.png').convert('RGB'),dtype=float);d={}
 for label,(x,y,X,Y) in [('cheek',(180,445,240,520)),('forehead',(350,165,435,235)),('lip',(359,628,440,646))]:
  c=a[y:Y,x:X];d[label]={'median_rgb':np.median(c,axis=(0,1)).tolist(),'median_r_minus_g':float(np.median(c[:,:,0]-c[:,:,1]))}
 widths=[]
 for y in range(694,716):
  c=a[y,150:650];ids=np.where((c[:,0]>125)&(c[:,0]>c[:,1]+8)&(c[:,0]>c[:,2]+8))[0]
  if len(ids)>100:widths.append(int(ids[-1]-ids[0]+1))
 d['lower_face_skin_width_y694_715_median_px']=float(np.median(widths))
 for start in [600,620]:
  ws=[]
  for y in range(start,start+20):
   c=a[y,100:700];ids=np.where((c[:,0]>120)&(c[:,0]>c[:,1]+8)&(c[:,0]>c[:,2]+8))[0]
   if len(ids)>100:ws.append(int(ids[-1]-ids[0]+1))
  d[f'exploratory_mandible_roi_y{start}_{start+19}_median_px']=float(np.median(ws))
 o['macros'][str(v)]=d
for v in [226,227,228,229]:
 p=R/f'v{v}-profile-105mm-24spp.png'
 if not p.exists():continue
 a=np.asarray(Image.open(p).convert('RGB'),dtype=float);l=a@np.array([.2126,.7152,.0722]);xs=[]
 for y in range(380,426):
  q=np.where((l[y,85:160]>80)&(a[y,85:160,0]>a[y,85:160,2]+15))[0]
  if len(q):xs.append(int(q[0]+85))
 o['profiles'][str(v)]={'nose_min_x':min(xs),'nose_median_edge_x':float(np.median(xs)),'roi':[85,380,160,426]}
(R/'face-pixel-study-v229.json').write_text(json.dumps(o,indent=2))
print(json.dumps(o,indent=2))
