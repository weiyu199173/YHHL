import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v146.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];hc=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Manual artistic comparison: source has softer cheek plane, less sharply arched brows and a compact rounded
# nose tip. Preserve V138 lower-face proportion and actual eye globe centers. This is not an identity scan.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.026 or z<.048 or z>.213 or X>.088:return Vector()
 w=smooth((-.026-y)/.041)
 # Slight prominent cheekbone volume near source under-eye at x±.04.
 cheek=-.0019*G(z,.132,.022)*G(X,.043,.016)
 dx=math.copysign(.0009*G(z,.130,.024)*G(X,.041,.018),x)
 # Subtle natural rounded alar width, soften overly projected tip.
 dx+=math.copysign(.00080*G(z,.119,.014)*G(X,.012,.008)*smooth(X/.006),x)
 dy=cheek+.00115*G(z,.117,.014)*G(X,0,.011)
 # Real lip margin a little flatter, not a broad flat line.
 dx+=math.copysign(.00055*G(z,.087,.010)*G(X,.024,.012),x)
 dy+=.00065*G(z,.078,.008)*G(X,0,.021)
 dz=.0009*G(z,.075,.007)*G(X,0,.023)
 # Relax highest outer brow arch, very slight inner brow toward center.
 dz-=.00135*G(z,.184,.011)*G(X,.048,.020)
 dx-=math.copysign(.00055*G(z,.183,.010)*G(X,.019,.010),x)
 return Vector((dx,dy,dz))*w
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
  if o.hide_render or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','eyelid','cheek','loose side','curved loose flyaway')):continue
  n,d=deform(o)
  if n:stats[o.name]=n
assert main[0]>600 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v147-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v147.blend'),compress=True)
(R/'facial-plane-study-v147.json').write_text(json.dumps({'actual_face_vertices_changed':main[0],'max_mm':main[1]*1000,'associated_geometry_points':stats,'eye_globes_unchanged':True,'manual_artistic_reference':True,'draft_not_accepted':True},indent=2))
