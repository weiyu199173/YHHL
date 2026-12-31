"""Actual same-camera pixel comparisons with explicit differing sample counts, descriptive not a calibrated skin score."""
from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd();regions={'forehead':(315,178,451,252),'nose_bridge':(376,374,425,497),'viewer_left_malar':(206,431,303,489),'viewer_right_malar':(499,431,596,489),'left_submalar':(186,500,292,567),'right_submalar':(509,500,615,567),'chin':(355,697,446,749),'lip':(324,631,478,682)}
a=np.asarray(Image.open(R/'v250-macro-165mm-24spp.png').convert('RGB'),dtype=float);out={}
for v in (250,251,252):
 f=R/f'v{v}-macro-165mm-24spp.png'
 if not f.exists() and v==252:f=R/'v252-macro-165mm-12spp.png'
 if not f.exists():continue
 b=np.asarray(Image.open(f).convert('RGB'),dtype=float);assert b.shape==a.shape;d={}
 for name,(x0,y0,x1,y1) in regions.items():
  c=b[y0:y1,x0:x1];ref=a[y0:y1,x0:x1];y=c@np.array([.2126,.7152,.0722]);diff=np.abs(c-ref)
  d[name]={'mean_RGB':c.mean(axis=(0,1)).tolist(),'mean_luma':float(y.mean()),'luma_p10_p90':np.percentile(y,[10,90]).tolist(),'mean_red_minus_green':float((c[...,0]-c[...,1]).mean()),'MAE_RGB_vs_V250':float(diff.mean())}
 out['V'+str(v)]={'samples':12 if '12spp' in f.name else 24,'regions':d}
(R/'skin-pixel-study-v252.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
