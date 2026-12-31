import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v160.blend'));s=bpy.context.scene
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Real front torso crop revealed the shoulder cap was too thin from the front, and the original
# reference has a more substantial angled red front-facing lip. Deform all independently editable
# cap, laminate, welt, existing V124 silver rim, and V156 inlays coherently, preserving body/sleeves.
def field(p):
 x,y,z=p;X=abs(x)
 if not .125<X<.255 or not -.12<z<.028:return Vector()
 outer=smooth((X-.139)/.036);front=smooth((.008-y)/.068);back=smooth((y-.020)/.060)
 # Front-facing cap projects slightly farther and drops toward lower/front edge. Rear remains gentler.
 # Upper silver insert follows same field, preserving actual layered design.
 dy=-.017*front*(.5+.5*outer)+.0035*back
 dz=-.014*front*(.65+.35*outer)-.004*back*outer
 dx=math.copysign(.0028*outer*front,x)
 return Vector((dx,dy,dz))
stats={}
for tag in ['R','L']:
 group=[o for o in s.objects if not o.hide_render and o.name.startswith(tag+' ') and any(k in o.name for k in ('V46 arched asymmetric layered shoulder','V124 smooth continuous front-back shoulder','V124 dark lower shoulder welt','V124 smooth silver upper shoulder insert','V124 graphite top shoulder welt','V156 true shoulder inner silver inlay'))]
 assert len(group)==15,(tag,len(group));n=0;mx=0;details={}
 for o in group:
  M=o.matrix_world;inv=M.inverted();num=0
  if o.type=='MESH':
   for v in o.data.vertices:
    p=M@v.co;d=field(p)
    if d.length>.00002:v.co=inv@(p+d);num+=1;mx=max(mx,d.length)
   o.data.update()
  elif o.type=='CURVE':
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=M@Vector(v.co[:3]);d=field(p)
     if d.length>.00002:v.co=(*(inv@(p+d)),1);num+=1;mx=max(mx,d.length)
  n+=num;details[o.name]=num
 assert n>1000
 stats[tag]={'actual_independent_objects':len(group),'actual_mesh_curve_points':n,'maximum_movement_mm':mx*1000,'details':details}
assert len(bpy.data.images)==5
s.render.filepath='//v161-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v161.blend'),compress=True)
(R/'shoulder-profile-study-v161.json').write_text(json.dumps({'actual_reposed_cosmetic_shouldercaps':stats,'original_organic_body_and_sleeves_unchanged':True,'draft_not_accepted':True},indent=2))
