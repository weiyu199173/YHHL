"""Render comparison layout only; input all actual same-camera Cycles
images. No reference art, no synthesized face, no retouching."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path('fit-004')
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(n,b=False):return ImageFont.truetype(bold if b else font,n,index=2)
# Actual dense source and selected shape at identical cameras, clean neck.
w,h=1512,1370;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((28,19),'V279  红莲｜高密度真实雕刻 · 同机位整体对照',font=f(34,True),fill='#f0eee9')
d.text((30,65),'相同光照与白模材质；不增加眼球尺寸、不继续拉扯原粗控制笼',font=f(20),fill='#b4bfc6')
names=[('front','正面'),('three-quarter','45°'),('profile','侧面')]
for i,(n,s)in enumerate(names):d.text((24+i*493+210,100),s,font=f(22,True),fill='#e4eaed')
for row,(label,text,col)in enumerate([('clean-basis','未雕刻｜V278真实细分3表面','#bdc9d1'),('clean-sculpt','实际高密度雕刻后｜V279','#a9dfbf')]):
 y=126+row*564;d.rounded_rectangle((18,y,1494,y+550),radius=9,fill='#20252a');d.text((35,y+9),text,font=f(22,True),fill=col)
 for i,(n,_)in enumerate(names):
  src=Image.open(D/(label+'-'+n+'.png')).convert('RGB').resize((450,506),Image.Resampling.LANCZOS);im.paste(src,(40+i*493,y+43))
d.text((28,1258),'高密度源：235,537点 / 470,528三角面；直接 sculpt 24,925点。',font=f(22,True),fill='#a9dfbf')
d.text((28,1292),'整体变化刻意保守；本轮并未证明整体还原精度进一步改善。',font=f(19),fill='#d3d9dc')
d.text((28,1324),'原控制笼与旧场景独立保留；实际高密度可开口颈接口，未完成骨骼/表情。',font=f(18),fill='#b8c4ca')
im.save(D/'V279-before-after-6views.jpg',quality=94,subsampling=0,optimize=True)
# Detail-specific actual macro.
w,h=1500,1210;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((25,16),'V279  高密度几何近景｜眼睑折线与嘴唇曲面',font=f(34,True),fill='#f0eee9')
d.text((27,65),'固定近景相机和灯光 · 直接修改真实细分顶点，不是化妆或贴图。',font=f(20),fill='#b4bfc6')
for i,t in enumerate(['源表面：细分3，未雕刻','V279：选中直接雕刻']):
 d.text((25+i*746,110),t,font=f(23,True),fill='#dbe2e6' if i==0 else '#a9dfbf')
for j,(group,caption)in enumerate([('eyes','真实上睑折线、眼角；保持实际眼裂及眼球接触'),('lips','唇体、唇峰与唇缝：保守的自然曲面调整')]):
 y=153+j*515
 for i,label in enumerate(['clean-basis','clean-sculpt']):
  src=Image.open(D/(label+'-macro-'+group+'.png')).convert('RGB').resize((720,460),Image.Resampling.LANCZOS);im.paste(src,(25+i*746,y))
 d.text((27,y+467),caption,font=f(19),fill='#b4bfc6')
d.text((27,1174),'局部真实改进；仍是白模试验、不是最终脸部验收。',font=f(19),fill='#e4d6c5')
im.save(D/'V279-macro-geometry-comparison.png',optimize=True)
im.save(D/'V279-macro-geometry-comparison.jpg',quality=94,subsampling=0,optimize=True)
# Physical 105 mm comparison.
w,h=1500,1048;im=Image.new('RGB',(w,h),'#15191d');d=ImageDraw.Draw(im)
d.text((25,16),'V279  105mm 实际近景｜未雕刻与高密度雕刻后',font=f(32,True),fill='#f0eee9')
d.text((27,62),'相同镜头、相同机位、相同光照，不靠妆容和后期伪造。',font=f(20),fill='#b4bfc6')
for i,label in enumerate(['clean-basis','clean-sculpt']):
 x=18+i*746;d.text((x+25,98),['源表面','V279 高密度雕刻'][i],font=f(22,True),fill='#e4eaed');src=Image.open(D/(label+'-105mm.png')).convert('RGB').resize((720,810),Image.Resampling.LANCZOS);im.paste(src,(x+12,133))
d.text((28,966),'细节雕刻的实际变化小于1mm，整体脸形暂不再次拉动。',font=f(20),fill='#a9dfbf')
d.text((28,1002),'仍需用户认可自然脸部比例之后再做皮肤、毛发、装备与表情。',font=f(18),fill='#b8c4ca')
im.save(D/'V279-105mm-comparison.jpg',quality=94,subsampling=0,optimize=True)
