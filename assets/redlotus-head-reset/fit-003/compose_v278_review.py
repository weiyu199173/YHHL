"""Layout actual same-camera/lighting renders. No generated raster assets
or reference art. The separate private review is not part of this file."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R=Path.cwd();D=R/'fit-003';B=R/'fit-002b'
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(n,b=False):return ImageFont.truetype(bold if b else font,n,index=2)
w,h=1512,1375;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((28,19),'V278  红莲｜新头部轮廓与五官解剖结构对照',font=f(34,True),fill='#f0eee9')
d.text((30,65),'真实可编辑网格 · 相同相机 / 尺度 / 光照 · 未加妆发、硬件与贴图',font=f(20),fill='#b4bfc6')
names=[('front','正面'),('three-quarter','45°'),('profile','侧面')]
for i,(n,s)in enumerate(names):d.text((24+i*493+210,100),s,font=f(22,True),fill='#e4eaed')
for row,(path,prefix,txt,col) in enumerate([(B,'detachable-','V277 A02  上一轮新头基准','#bdc9d1'),(D,'selected-detachable-','V278 A04  本轮解剖候选','#a9dfbf')]):
 y=126+row*564;d.rounded_rectangle((18,y,1494,y+550),radius=9,fill='#20252a');d.text((35,y+9),txt,font=f(22,True),fill=col)
 for i,(n,_)in enumerate(names):
  src=Image.open(path/(prefix+n+'.png')).convert('RGB').resize((450,506),Image.Resampling.LANCZOS)
  im.paste(src,(40+i*493,y+43))
d.text((28,1258),'固定相机下颌 P90：5.86% → 1.87%   正面 P90：3.91% → 2.98%',font=f(22,True),fill='#a9dfbf')
d.text((28,1292),'中间唇缝：2.0 → 0.8 mm；眼球独立均匀放大 7.5%，未额外拉扯成椭球。',font=f(19),fill='#d3d9dc')
d.text((28,1324),'侧面中位 2.17% → 1.49%，P90 基本不变；源内部相交仍待清理，实际检测无新增。',font=f(18),fill='#b8c4ca')
d.text((28,1350),'结构研究，非最终角色或用户验收。',font=f(17),fill='#b8c4ca')
im.save(D/'V278-before-after-6views.png',optimize=True);im.save(D/'V278-before-after-6views.jpg',quality=94,subsampling=0,optimize=True)
# Identical 105mm camera perspective, actual close-up after and before.
w,h=1500,1048;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((25,16),'V278  真实 105mm 近景：嘴唇、眼睑与下颌',font=f(32,True),fill='#f0eee9')
d.text((27,62),'同一近景机位与光照，不靠材质、美颜或妆发改变形状。',font=f(20),fill='#b4bfc6')
for i,(path,label) in enumerate([(B/'V277-face-105mm-neutral.png','V277 上一轮'),(D/'V278-face-105mm-neutral.png','V278 本轮')]):
 x=18+i*746;d.text((x+25,98),label,font=f(22,True),fill='#e4eaed');src=Image.open(path).convert('RGB').resize((720,810),Image.Resampling.LANCZOS);im.paste(src,(x+12,133))
d.text((28,966),'从较宽的下颌收向设计目标；唇体积与唇间距离在真实网格上调整，保留两只独立眼球。',font=f(20),fill='#a9dfbf')
d.text((28,1002),'白模尚未进行最终表情、妆发、口腔、贴图及骨骼权重验收。',font=f(18),fill='#b8c4ca')
im.save(D/'V278-105mm-comparison.jpg',quality=94,subsampling=0,optimize=True)
