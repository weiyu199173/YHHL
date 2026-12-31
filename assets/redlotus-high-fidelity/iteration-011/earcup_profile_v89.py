import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v88.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 group=[]
 for o in col.objects:
  if o.hide_render or not o.name.startswith(tag+' ') or o.type not in ('MESH','CURVE'):continue
  if any(k in o.name.lower() for k in ('independent round earcup | ','refined rounded silver ','fine graphite edge on round silver housing','silver housing tiny countersunk accent')):group.append(o)
 assert len(group)>22
 # Increase the round/oval side silhouette primarily in depth and slightly in height,
 # leaving the frontal silhouette thickness unchanged. Whole assembly and attachment translation follow.
 C=Vector((sg*.091,-.017,.166));T=Matrix.Translation(C)@Matrix.Diagonal((1.0,1.31,1.08,1.0))@Matrix.Translation(-C)
 def bbox():
  P=[o.matrix_world@Vector(v) for o in group if 'mount_' not in o.name for v in o.bound_box];return [[min(p[i] for p in P),max(p[i] for p in P)] for i in range(3)]
 before=bbox()
 for o in group:
  if 'mount_' in o.name:
   a=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8;M=o.matrix_world.copy();M.translation+=T@a-a;o.matrix_world=M
  else:o.matrix_world=T@o.matrix_world
 # Art costume cable points near ear maintain local connection; fade displacement away from attachment region.
 def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
 npts=0
 for o in col.objects:
  if o.hide_render or o.type!='CURVE' or o in group:continue
  if not any(k in o.name.lower() for k in ('wire','cable','end grommet','decorative end','loop','arc')):continue
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3])
    w=smooth((sg*p.x-.063)/.023)*smooth((.178-sg*p.x)/.04)*smooth((.076-abs(p.y+.017))/.025)*smooth((.073-abs(p.z-.166))/.021)
    if w<.001:continue
    q=p+(T@p-p)*w;v.co=(*(inv@q),1);npts+=1
 stats[tag]={'independent_round_assembly_parts':len(group),'before_bounds':before,'after_bounds':bbox(),'local_cable_points_repositioned':npts}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v89-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v89.blend'),compress=True)
(R/'earcup-profile-study-v89.json').write_text(json.dumps({'sides':stats,'scale_xyz':[1,1.31,1.08],'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V89 true side head inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.0,-.02,.16);c.rotation_euler=(Vector((0,0,.16))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=25;s.render.filepath=str(R/'v89-side-head-study.png');bpy.ops.render.render(write_still=True)
# Provide true geometry inventory from this exact master for fitting next costume parts.
for o in s.objects:
 if o.hide_render or o.type!='MESH':continue
 if any(k in o.name.lower() for k in ('breast','chest','corset','torso','jacket','suit','vest','harness','round earcup','silver housing')):
  p=[o.matrix_world@Vector(v) for v in o.bound_box]
  print('GEOM',o.name,tuple(round(min(q[i] for q in p),4) for i in range(3)),tuple(round(max(q[i] for q in p),4) for i in range(3)),[m.name for m in o.data.materials])
