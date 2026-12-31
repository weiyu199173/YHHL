from PIL import Image
import numpy as np,json
from pathlib import Path
R=Path.cwd()
out={'roi':[307,638,487,664],'roi_pixel_count':4680,'luma':'0.2126 R + 0.7152 G + 0.0722 B, 8-bit image','method':'same 165mm 800x960 24spp camera and scene; pixel diagnostic, not a perceptual acceptance score','versions':{}}
for v in [221,222,223,224]:
 a=np.asarray(Image.open(R/f'v{v}-macro-165mm-24spp.png').convert('RGB'),dtype=float)
 l=a[638:664,307:487]@np.array([.2126,.7152,.0722])
 out['versions'][str(v)]={'below_60':int((l<60).sum()),'below_35':int((l<35).sum()),'median':float(np.median(l))}
(R/'lip-seam-pixel-study-v224.json').write_text(json.dumps(out,indent=2))
