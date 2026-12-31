import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v63.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
M={}
for sg in (-1,1):
 C=Vector((sg*.229,-.014,-.245));M[sg]=Matrix.Translation(C)@Matrix.Rotation(-sg*math.radians(5.0),4,'Y')@Matrix.Translation(-C)
def deform(p):
 x,y,z=p;sg=1 if x>0 else -1
 if abs(x)<.168 or z>-.195 or z<-.78:return p
 w=smooth((abs(x)-.168)/.030)*smooth((-.195-z)/.096)
 return p.lerp(M[sg]@p,w)
stats={}
for o in (body,shell):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;q=deform(p);d=(q-p).length
  if d>.00004:v.co=inv@q;n+=1;mx=max(mx,d)
 o.data.update();stats[o.name]={'real_vertices':n,'max_displacement_mm':mx*1000}
# Apply exact rigid articulation to complete separately editable distal costume pieces, rather than distorting the plates.
nrigid={};curves={};done=set()
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 N=0;C=0
 for objcol in [bpy.data.collections['08 '+label+' forearm & wrist costume panels'],bpy.data.collections['09 '+label+' glove and individual finger panels']]:
  for o in objcol.objects:
   if o.hide_render or o.type not in ('MESH','CURVE') or o in done:continue
   o.matrix_world=M[sg]@o.matrix_world;done.add(o);N+=1
 # Upper arm and elbow ornaments stay fixed; their existing curved lines follow actual arm joints at distal end.
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament']
 for o in col.objects:
  if o.hide_render or o.type!='CURVE' or o in done:continue
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);q=deform(p)
    if (q-p).length>.00004:v.co=(*(inv@q),1);C+=1
  done.add(o)
 # Any distal forearm visual item previously classified under torso/shoulder because of a cable name.
 other=0
 for o in s.objects:
  if o.hide_render or o.type not in ('MESH','CURVE') or o in done or o in (body,shell) or not o.name.startswith(tag+' '):continue
  p=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
  if sg*p.x<.195 or not -.7<p.z<-.315:continue
  if not any(k in o.name.lower() for k in ('forearm','wrist','glove','finger','dorsal hand')):continue
  o.matrix_world=M[sg]@o.matrix_world;done.add(o);other+=1
 nrigid[tag]=[N,other];curves[tag]=C
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v64-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v64.blend'),compress=True)
(R/'relaxed-arm-pose-study-v64.json').write_text(json.dumps({'organic_garment_actual_deformation':stats,'rigid_distal_mesh_curve_objects_transformed':nrigid,'upper_arm_curve_points_blended':curves,'pose_rotation_degrees':5.,'draft_not_accepted':True},indent=2))
s.render.resolution_x=900;s.render.resolution_y=1350;s.cycles.samples=32;s.render.filepath=str(R/'v64-front-study.png');bpy.ops.render.render(write_still=True)
