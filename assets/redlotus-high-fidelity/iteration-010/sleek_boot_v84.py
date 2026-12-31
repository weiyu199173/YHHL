import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v83.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
stats={}
centers={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];sole=s.objects[tag+' V36 new rounded boot | sole']
 P=[sole.matrix_world@Vector(v) for v in sole.bound_box];cx=(min(p.x for p in P)+max(p.x for p in P))/2
 bottom=min(p.z for p in P);top=max(p.z for p in P);centers[sg]=(cx,bottom,top)
 def warp(p):
  q=p.copy();w=smooth((-.088-p.y)/.066)
  q.x=cx+(p.x-cx)*(1-.055*w)
  if p.z>top:q.z=top+(p.z-top)*(1-.18*w)
  q.y=p.y-.006*w
  return q
 before={};after={};changed=0
 for o in col.objects:
  if o.hide_render or o.type not in ('MESH','CURVE') or not o.name.startswith(tag+' '):continue
  if not any(k in o.name for k in ('V36 new rounded boot | upper','V36 new rounded boot | sole','V36 continuous fitted real silver toe cap','V36 toe upper fitted dark seam','V36 fitted boot side seam','V37 densely conformed curved red lacing tongue','V37 tongue dark binding seam','V43 truly crossed fitted dark lace','V37 actual fitted dark metal eyelet','V37 actual dark eyelet center')):continue
  n=0;inv=o.matrix_world.inverted()
  if o.type=='MESH':
   for v in o.data.vertices:
    p=o.matrix_world@v.co;q=warp(p)
    if (q-p).length>.00004:v.co=inv@q;n+=1
   o.data.update()
  else:
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);q=warp(p)
     if (q-p).length>.00004:v.co=(*(inv@q),1);n+=1
  changed+=n
 stats[tag]={'actual_boot_and_laces_points_refined':changed,'actual_sole_top_world_z':top,'toe_width_scale_max':.945,'toe_height_scale_max':.82,'toe_extension_mm':6}
# Align underlying anatomy with the actual slimmer outer boot; do not let the toe shell overlap the original foot.
cnt=0
for v in body.data.vertices:
 p=v.co
 if p.z> -1.31 or p.y>-.088:continue
 sg=1 if p.x>0 else -1;cx,bottom,top=centers[sg];w=smooth((-.088-p.y)/.066)
 p.x=cx+(p.x-cx)*(1-.055*w)
 if p.z>top:p.z=top+(p.z-top)*(1-.18*w)
 p.y-=.006*w;cnt+=1
body.data.update();stats['underlying_foot_points']=cnt
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v84-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v84.blend'),compress=True)
(R/'sleek-boot-study-v84.json').write_text(json.dumps({'stats':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V84 actual boot close inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.62,-.82,-1.12);cam.rotation_euler=(Vector((0,-.03,-1.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;s.camera=cam;s.render.resolution_x=720;s.render.resolution_y=720;s.cycles.samples=24;s.render.filepath=str(R/'v84-boot.png');bpy.ops.render.render(write_still=True)
