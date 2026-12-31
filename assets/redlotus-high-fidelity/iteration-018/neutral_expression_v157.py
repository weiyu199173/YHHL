import bpy,json,math
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v156.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];hc=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Actual V153 portrait: lower-face length visibly greater than the original drawn reference, heavy
# inner-brow angle, downturned lips and dark eye corners. Modest coherent facial sculpt only,
# not a biometric fit. The face is a fictional character with original artistic references.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.022 or z<.031 or z>.21 or X>.087:return Vector()
 w=smooth((-.022-y)/.051)
 # Correct only part of the now-long lower face, keep neck silhouette and chin angularity.
 jaw=.0055*G(z,.052,.025)*G(X,0,.055)*smooth((z-.031)/.014)
 lip=.0018*G(z,.084,.015)*G(X,0,.034)
 nose=.0012*G(z,.119,.015)*G(X,0,.016)
 # Relax inner brow/interbrow shadow and retain source's defined outer brow.
 brow=.00155*G(z,.180,.010)*G(X,.019,.014)
 # Modest opening at upper eyelid and slightly soft lower lid, no shift of eye globes.
 upper=.00065*G(z,.169,.005)*G(X,.037,.013)
 lower=-.00035*G(z,.154,.005)*G(X,.037,.013)
 corners=.0010*G(z,.087,.007)*G(X,.025,.008)
 # A more neutral lip line and less bulky lower-lip projection.
 dy=.0008*G(z,.079,.006)*G(X,0,.018)-.00035*G(z,.112,.012)*G(X,.034,.018)
 return Vector((0,dy*w,w*(jaw+lip+nose+brow+upper+lower+corners)))
def deform(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.000035:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
  o.data.update()
 elif o.type=='CURVE':
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000035:v.co=(*(inv@(p+d)),1);n+=1;mx=max(mx,d.length)
 return n,mx
main=deform(body);stats={}
for c in (fc,hc):
 for o in c.objects:
  if o.hide_render or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','eyelid','cheek','loose side','curved loose flyaway','v151')):continue
  n,d=deform(o)
  if n:stats[o.name]=n
# Slightly less harsh lower/corner makeup on actual point pigment field; isolate original texture.
a=body.data.color_attributes['MakeupMasksV11'];pig=0
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if y>-.028 or not .141<z<.188 or not .013<X<.070:continue
 c=list(a.data[v.index].color);w=G(z,.158,.013)*G(X,.045,.021)
 if c[2]>.04 and w>.04:
  c[2]*=1-.14*w;a.data[v.index].color=c;pig+=1
assert main[0]>500 and pig>100 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v157-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v157.blend'),compress=True)
(R/'neutral-expression-study-v157.json').write_text(json.dumps({'actual_face_vertices':main[0],'max_displacement_mm':main[1]*1000,'actual_associated_deformed_points':stats,'actual_pigment_vertices':pig,'eye_globes_unchanged':True,'manual_artistic_comparison_not_biometric':True,'draft_not_accepted':True},indent=2))
