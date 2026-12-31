import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v124.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];hc=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.025 or z<.045 or z>.212 or X>.09:return Vector()
 w=smooth((-.025-y)/.043)
 # More relaxed source-like narrow eye opening, with restrained interior brow tension and no globe translation.
 lid=G(X,.035,.017)*G(z,.175,.008)*smooth((z-.164)/.006)
 lower=.00055*G(X,.036,.018)*G(z,.158,.006)*smooth((.165-z)/.004)
 brow=-.00125*G(X,.023,.014)*G(z,.184,.009)+.00030*G(X,.057,.012)*G(z,.184,.009)
 dz=-.00120*lid+lower+brow
 # Narrow the outer lip corners without collapsing center lip volume; gently soften round nose tip protrusion.
 dx=-math.copysign(.0012*G(X,.027,.014)*G(z,.091,.013)*smooth(X/.009),x)
 nose=.00105*G(X,0,.012)*G(z,.121,.014)
 lowerlip=-.00085*G(X,0,.019)*G(z,.081,.0068)
 upperlip=-.00030*G(X,.008,.0075)*G(z,.094,.005)
 chin=-.00045*G(X,0,.019)*G(z,.056,.014)
 dz+=.00065*G(X,.008,.005)*G(z,.096,.004)-.0004*G(X,.025,.008)*G(z,.087,.006)
 return Vector((dx,nose+lowerlip+upperlip+chin,dz))*w
def mod(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.000025:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000025:v.co=(*(inv@(p+d)),1);n+=1;mx=max(mx,d.length)
 return n,mx
main=mod(body);stats={}
for col in (fc,hc):
 for ob in col.objects:
  if ob.hide_render or ob.type not in ('MESH','CURVE') or not any(k in ob.name.lower() for k in ('brow','lash','eyelid','cheek','loose side','curved loose flyaway')):continue
  n,d=mod(ob)
  if n:stats[ob.name]=n
assert main[0]>300 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v125-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v125.blend'),compress=True)
(R/'face-expression-study-v125.json').write_text(json.dumps({'actual_face_vertices_changed':main[0],'actual_max_displacement_mm':main[1]*1000,'actual_associated_geometry_points':stats,'eye_globes_and_licensed_texture_unchanged':True,'manual_artistic_reference_not_identity_scan':True,'draft_not_accepted':True},indent=2))
