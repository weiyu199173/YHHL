import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v79.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# A mild actual knee stance adjustment, retain narrower V68 foot stance.
def move(z):
 return .0065*math.exp(-((z+.94)/.115)**2)*smooth((-.70-z)/.09)*smooth((z+1.23)/.085)
def F(p,side=None):
 q=p.copy();sg=side or (1 if p.x>=0 else -1);q.x+=sg*move(p.z);return q
stats={}
for o in (body,shell):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if not -.123-1.20<p.z<-.73 or abs(p.x)>.18 or abs(p.x)<.005:continue
  q=F(p);d=(q-p).length
  if d>.000035:v.co=inv@q;n+=1;mx=max(mx,d)
 o.data.update();stats[o.name]={'actual_points':n,'max_millimetres':mx*1000}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 rigid=0;flex=0
 for cn in ['10A '+label+' thigh and slanted leg band','10B '+label+' knee & shin shell']:
  col=bpy.data.collections[cn]
  for o in col.objects:
   if o.hide_render or o.type not in ('MESH','CURVE'):continue
   c=sum((o.matrix_world@Vector(p) for p in o.bound_box),Vector())/8
   if move(c.z)<.00004:continue
   if o.type=='MESH' and any(k in o.name.lower() for k in ('knee guard |','side knee','knee side','rear knee','knee pad','knee accent')):
    M=o.matrix_world.copy();M.translation.x+=sg*move(c.z);o.matrix_world=M;rigid+=1
   elif o.type=='CURVE':
    inv=o.matrix_world.inverted()
    for sp in o.data.splines:
     if sp.type!='POLY':continue
     for v in sp.points:
      p=o.matrix_world@Vector(v.co[:3]);v.co=(*(inv@F(p,sg)),1);flex+=1
   else:
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
     p=o.matrix_world@v.co;v.co=inv@F(p,sg);flex+=1
    o.data.update()
 stats[tag]={'independent_rigid_piece_translations':rigid,'flexible_mesh_curve_points':flex}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v80-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v80.blend'),compress=True)
(R/'knee-gap-study-v80.json').write_text(json.dumps({'stats':stats,'max_knee_outward_mm':6.5,'foot_pose_preserved':True,'draft_not_accepted':True},indent=2))
s.render.resolution_x=900;s.render.resolution_y=1350;s.cycles.samples=30;s.render.filepath=str(R/'v80-front-study.png');bpy.ops.render.render(write_still=True)
