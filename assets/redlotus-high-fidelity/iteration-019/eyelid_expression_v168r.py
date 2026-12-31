import bpy,json,math
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v167r.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Manual fictional source close-up against real V163/V167: current eyes slightly too narrow and
# inner brows look stern. Small coherent actual eyelid geometry change, not facial recognition,
# no movement of actual eye globes and no photo texture projection.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.025 or not .133<z<.205 or not .010<X<.077:return Vector()
 front=smooth((-.025-y)/.045)
 # Upper lid opening centered over each actual iris, preserve the corners; lower lid slightly lower.
 up=.00125*G(z,.168,.0065)*G(X,.036,.015)
 down=-.00076*G(z,.153,.0055)*G(X,.036,.014)
 brow=.0009*G(z,.182,.010)*G(X,.019,.013)-.00035*G(z,.184,.010)*G(X,.053,.011)
 # Preserve organic lid curvature and soften outer edge projection slightly.
 dy=.00024*G(z,.166,.011)*G(X,.057,.011)
 return Vector((0,dy,up+down+brow))*front
def deform(o):
 M=o.matrix_world;inv=M.inverted();count=0;mx=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=M@v.co;d=field(p)
   if d.length>.000025:v.co=inv@(p+d);count+=1;mx=max(mx,d.length)
  o.data.update()
 elif o.type=='CURVE':
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=M@Vector(v.co[:3]);d=field(p)
    if d.length>.000025:v.co=(*(inv@(p+d)),1);count+=1;mx=max(mx,d.length)
 return count,mx
n,mx=deform(body);stats={}
for o in fc.objects:
 if o.hide_render or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','eyelid','wetline')):continue
 j,d=deform(o)
 if j:stats[o.name]=j
assert n>200 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v168-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v168.blend'),compress=True)
(R/'eyelid-expression-study-v168.json').write_text(json.dumps({'actual_organic_face_vertices':n,'maximum_actual_displacement_mm':mx*1000,'actual_associated_brow_lash_points':stats,'actual_eye_globes_unchanged':True,'manual_artistic_comparison_not_biometric':True,'draft_not_accepted':True},indent=2))
