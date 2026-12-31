import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v117.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
core=s.objects['Rear cyan center luminous face'];C=sum((core.matrix_world@Vector(v) for v in core.bound_box),Vector())/8
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
# Source ponytail ends split softly just above exposed circular back decoration.
# Move real hair geometry, not the back ornament, and never remove hair in final rendering.
def field(p):
 x,y,z=p
 if y<C.y-.022 or abs(x-C.x)>.075 or abs(z-C.z)>.088:return Vector()
 rear=smooth((y-(C.y-.022))/.027);local=g(z,C.z+.007,.039)*g(x,C.x,.035)*rear
 dz=.026*local*g(x,C.x,.026)
 dx=(x-C.x)*.54*local
 dy=.0018*local
 return Vector((dx,dy,dz))
stats={};n=0;mx=0
names=('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V39 independent rear wave fibers family','natural shorter nape wave','V113 physical rear','V113 natural separate rear')
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in names):continue
 inv=o.matrix_world.inverted();cnt=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.00005:v.co=inv@(p+d);cnt+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.00005:v.co=(*(inv@(p+d)),1);cnt+=1;mx=max(mx,d.length)
 if cnt:stats[o.name]=cnt;n+=cnt
assert n>1000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v118-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v118.blend'),compress=True)
(R/'rear-insignia-clearance-study-v118.json').write_text(json.dumps({'actual_core_center':list(C),'actual_affected_hair_points':n,'maximum_displacement_mm':mx*1000,'actual_mesh_and_curves_reposed':stats,'actual_blue_ornament_unchanged':True,'draft_not_accepted':True},indent=2))
