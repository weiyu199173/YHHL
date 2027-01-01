"""Layout actual renders only (no image synthesis, no private reference art)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os
D=Path.cwd()/os.environ.get('FIT_DIR','fit-002b')
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(n,b=False):return ImageFont.truetype(bold if b else font,n,index=2)
w,h=1512,1364;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((28,19),'V277  红莲｜全新女头拓扑 · 多视角比例拟合',font=f(34,True),fill='#f0eee9')
d.text((30,65),'实际 Blender 白模渲染 · 同一尺度、同一照明 · 不是原扭曲脸的局部修补',font=f(20),fill='#b4bfc6')
names=[('front','正面'),('three-quarter','45°'),('profile','侧面')]
for i,(n,s)in enumerate(names):
 x=24+i*493;d.text((x+210,99),s,font=f(22,True),fill='#e4eaed')
for row,(label,txt,col) in enumerate([('baseline','A00  新女基体｜未拟合','#bdc9d1'),('fitted','A01  新女基体｜拟合后','#a9dfbf')]):
 y=126+row*564;d.rounded_rectangle((18,y,1494,y+550),radius=9,fill='#20252a')
 d.text((35,y+9),txt,font=f(22,True),fill=col)
 for i,(n,_) in enumerate(names):
  src=Image.open(D/f'{label}-{n}.png').convert('RGB')
  # Same framing in both rows; crop the temporary ragged neck bottom only.
  src=src.crop((0,0,640,685)).resize((462,494),Image.Resampling.LANCZOS)
  im.paste(src,(34+i*493,y+48))
d.text((28,1259),'下颌标注中位误差 7.80% → 2.79%  ·  正面 P90 7.68% → 3.91%',font=f(22,True),fill='#a9dfbf')
d.text((28,1295),'侧面指标未改善：P90 3.06% → 3.28%。无新增 BVH 相交诊断，但源内部仍需清理。',font=f(19),fill='#d3d9dc')
d.text((28,1324),'仅几何比例研究，五官细节、毛发、妆容、硬件、权重均未完成；颈环另有独立实模。',font=f(18),fill='#b8c4ca')
im.save(D/'V277-before-after-6views.png',optimize=True)
im.save(D/'V277-before-after-6views.jpg',quality=94,subsampling=0,optimize=True)
# Detachable geometry: the actual full front, profile and under-neck render.
w,h=1512,670;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((25,16),'A02  独立可拆卸头部｜平面颈部接口',font=f(34,True),fill='#f0eee9')
d.text((27,60),'保留 A00/A01 源拓扑场景  ·  68顶点/68边 · 单一连通颈环',font=f(21),fill='#b4bfc6')
for i,(n,t) in enumerate([('detachable-front','正面'),('detachable-profile','侧面'),('detachable-neck-interface','颈环底部')]):
 x=24+i*493;d.text((x+175,102),t,font=f(22,True),fill='#e4eaed');src=Image.open(D/f'{n}.png').convert('RGB').resize((450,506),Image.Resampling.LANCZOS);im.paste(src,(x+15,139))
d.text((28,645),'实际开口接口，尚未与原有躯干、颈部机械件、骨骼匹配。',font=f(17),fill='#b8c4ca')
im.save(D/'V277-detachable-interface-review.jpg',quality=94,subsampling=0,optimize=True)
