import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v109r.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def gauss(x,c,w):return math.exp(-((x-c)/w)**2)
# Source ponytail gathers more strongly at the crown, widening at shoulders with a less pointed central end.
# Real existing discrete volume and individual strand paths share the exact same smooth field.
def field(p):
 x,y,z=p
 if y<.035 or not -.28<z<.31:return Vector()
 root=gauss(z,.245,.065)*smooth((y-.035)/.045)
 mid=gauss(z,.055,.100)*smooth((y-.035)/.045)
 tip=smooth((-.075-z)/.16)*smooth((y-.035)/.05)
 # More precise upper gather, retain mid-length volume and lift central hanging ends above the blue back insignia.
 dx=-x*.25*root + x*.065*mid
 dy=-.006*root+.004*mid
 dz=.0055*root+.016*tip*gauss(x,0,.055)
 return Vector((dx,dy,dz))
stats={};n=0;mx=0
select=('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V39 independent rear wave fibers family','natural shorter nape wave')
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in select):continue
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
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v111-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v111.blend'),compress=True)
(R/'ponytail-gather-study-v111.json').write_text(json.dumps({'physical_hair_points_reposed':n,'max_displacement_mm':mx*1000,'upper_root_width_reduction_max_percent':25,'central_tip_raise_max_mm':16,'affected_mesh_and_curve_points':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V111 true rear hairstyle inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.12,1.18,.13);cam.rotation_euler=(Vector((0,.035,.065))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.66;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=980;s.cycles.samples=30;s.render.filepath=str(R/'v111-hair.png');bpy.ops.render.render(write_still=True)
