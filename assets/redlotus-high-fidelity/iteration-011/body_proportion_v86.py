import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v84.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character'];body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
# Source full-body line has slightly shorter torso and higher pelvis relative to whole height.
# A smooth vertical field keeps head, neck, feet untouched, shortens torso and lengthens upper thigh.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def dz(z):
 if not -.96<z<-.055:return 0.
 return .034*smooth((z+.96)/.43)*smooth((-.055-z)/.475)
def F(p):
 q=p.copy();q.z+=dz(p.z);return q
def deform(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if abs(p.x)>.171 and p.z<-.20:continue
  q=F(p);d=(q-p).length
  if d>.00004:v.co=inv@q;n+=1;mx=max(mx,d)
 o.data.update();return {'actual_points':n,'max_displacement_mm':mx*1000}
stats={o.name:deform(o) for o in (body,shell)}
def ctr(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
rigid=[];flex=[];done=set()
for c in char.children:
 if not c.name.startswith(('05 ','06 ','V51 ','10A ')):continue
 for o in c.objects:
  if o.hide_render or o.type not in ('MESH','CURVE') or o in done or o in (body,shell):continue
  done.add(o);p=ctr(o)
  if dz(p.z)<.00008:continue
  # Soft suit-related surfaces follow vertical field; rigid ornaments translate as separate pieces.
  if o.type=='CURVE':
   inv=o.matrix_world.inverted();n=0
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     q=o.matrix_world@Vector(v.co[:3]);Q=F(q)
     if (Q-q).length>.00004:v.co=(*(inv@Q),1);n+=1
   if n:flex.append((o.name,n))
  elif any(k in o.name.lower() for k in ('fitted front harness','fitted rear harness','ribbed harness band','actual corrugated','zipper','waist belt','waistband panel','waist panel','side seam','jacket','belly mount','thigh belt','diagonal band','rear outer thigh','rear spine frame','spine shell')):
   r=deform(o);flex.append((o.name,r['actual_points']))
  else:
   M=o.matrix_world.copy();M.translation.z+=dz(p.z);o.matrix_world=M;rigid.append((o.name,dz(p.z)*1000))
# Existing hands remain unchanged. Lower hardware below knee remains unchanged and boots keep grounding.
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v86-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v86.blend'),compress=True)
(R/'body-proportion-study-v86.json').write_text(json.dumps({'anatomical_deformation':stats,'coherently_repositioned_rigid_objects':rigid,'flexible_paths':flex,'pelvis_vertical_shift_mm':34,'fixed_head_and_foot':True,'draft_not_accepted':True},indent=2))
s.render.resolution_x=900;s.render.resolution_y=1350;s.cycles.samples=30;s.render.filepath=str(R/'v86-front-study.png');bpy.ops.render.render(write_still=True)
