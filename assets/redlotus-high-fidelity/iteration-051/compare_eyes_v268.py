"""Measure actual same-camera rendered pixel statistics; fixed spatial ROIs from previous image."""
from pathlib import Path
from PIL import Image
import numpy as np,json
R=Path.cwd()
def load(n):return np.asarray(Image.open(R/n).convert('RGB'), dtype=np.float32)
old=load('v267-eye-detail-240mm-24spp.png');diag=load('diagnostic-v267-no-cornea-240mm.png');new=load('v268-eye-detail-240mm-24spp.png')
box={'left_iris':(222,249,301,307),'right_iris':(668,247,748,308),'left_sclera':(179,266,210,293),'right_sclera':(763,264,785,289),'forehead':(393,35,566,121),'left_brow':(207,174,306,211),'cheek':(366,366,398,412)}
def stats(a):
 y=.2126*a[...,0]+.7152*a[...,1]+.0722*a[...,2];sat=(a.max(axis=2)-a.min(axis=2))
 return {'median_RGB':np.median(a.reshape(-1,3),axis=0).tolist(),'median_luma':float(np.median(y)),'pixels_luma_gt_130':int((y>130).sum()),'pixels_bright_neutral_luma_gt_145_rgb_spread_lt_35':int(((y>145)&(sat<35)).sum()),'median_red_minus_blue':float(np.median(a[...,0]-a[...,2]))}
ret={}
for name,(x,y,xx,yy) in box.items():
 a,b,c=[i[y:yy,x:xx]for i in (old,diag,new)];ret[name]={'baseline':stats(a),'cornea_hidden_diagnostic':stats(b),'new_material':stats(c),'pixel_MAE_before_after':float(np.abs(a-c).mean()),'pixel_MAE_before_no_cornea':float(np.abs(a-b).mean())}
(R/'eye-optics-pixel-study-v268.json').write_text(json.dumps({'ROIs':box,'stats':ret,'scope':'actual 240mm same camera lighting and render settings; brightness threshold descriptive, not direct physical reflection measurement; stochastic render changes possible'},indent=2))
print(json.dumps(ret,indent=2))
