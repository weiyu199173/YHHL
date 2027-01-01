from PIL import Image
import numpy as np,json
from pathlib import Path
a,b=[np.asarray(Image.open(f'v{v}-actual-iris-basecolor-uv.png').convert('RGB'),dtype=np.int16)for v in (267,268)]
maskA=a.max(2)>0;maskB=b.max(2)>0;common=maskA&maskB;d=np.abs(a-b).max(2)
report={'actual_size':list(a.shape[:2]),'nonblack_before':int(maskA.sum()),'nonblack_after':int(maskB.sum()),'common_nonblack_texels':int(common.sum()),'changed_more_than_4':int((common&(d>4)).sum()),'changed_more_than_16':int((common&(d>16)).sum()),'median_common_max_delta':float(np.median(d[common])),'max_delta':int(d.max()),'scope':'actual Cycles emission UV bake, not occupancy mask or full PBR'}
assert common.sum()>500 and (common&(d>4)).sum()>100
Path('iris-uv-comparison-v268.json').write_text(json.dumps(report,indent=2));print(report)
