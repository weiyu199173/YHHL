from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
d=Path('fit-011');im=Image.open(d/'V286-08-seven-expression-actual-grid.png').convert('RGB');w,h=im.size
c=Image.new('RGB',(w,h+50),(22,25,27));c.paste(im,(0,45));draw=ImageDraw.Draw(c);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
draw.text((16,8),'GNM 08 / same synthetic identity • actual 3D expression states',font=f,fill='#edf1f4')
for i,label in enumerate(['NEUTRAL','SOFT SMILE','HAPPY','WIDE SMILE','SURPRISE','SQUINT','PUCKER']):
 x=int((i%4+.5)*w/4);y=49+int(i//4*h/2);bb=draw.textbbox((0,0),label,font=f);draw.text((x-(bb[2]-bb[0])//2,y),label,font=f,fill='#e4ebf0')
c.save(d/'V286-08-expression-comparison.jpg',quality=94,subsampling=0)
