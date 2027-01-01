"""Independent post-render re-inference of source and new candidates.
Only aggregate errors saved. This is a model proxy, not measured 3D truth."""
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parent
def shape(name):
 a=np.load(D/(name+'-landmarks-private.npz'));p=a['points'];r=a['pose'][:3,:3];p=p*np.array([1,-1,-1]);p=p@r;p-=p[[468,473]].mean(0);p*=64.5/np.linalg.norm(p[468]-p[473]);return p[:,[0,2,1]]*np.array([1,-1,1])
target=(shape('front-face-crop')+shape('上身细节'))/2
regions={'eyes':[33,133,159,145,160,144,158,153,263,362,386,374,385,380,387,373],'nose':[1,2,4,5,6,19,94,97,326,98,327,129,358,168,195,197,122,351,64,294],'lips':[61,291,0,17,37,267,39,269,40,270,185,409,91,321,84,314,181,405,146,375,78,308,13,14],'jaw':[152,148,377,176,400,149,378,150,379,169,394,172,397,136,365,58,288,132,361]}
allid=np.array(sorted(set(sum(regions.values(),[]))))
out={}
for key in ['B','C']:
 out[key]={}
 for tag in ['source','fitted']:
  p=shape(f'V281-{key}-{tag}-front');dd=np.linalg.norm((p-target)[:,[0,2]],axis=1);r={}
  for name,ids in [('all_selected',allid),*regions.items()]:
   r[name]={'n':len(ids),'median_mm_proxy':float(np.median(dd[ids])),'p90_mm_proxy':float(np.percentile(dd[ids],90))}
  out[key][tag]=r
json.dump({'method':'post-render local 3D landmark model re-inference, frontal xz proxy normalized to 64.5 mm interpupil; no objective 3D or aesthetic validation','results':out},open(D/'V281-reinference-comparison.json','w'),indent=2)
print(json.dumps(out,indent=2))
