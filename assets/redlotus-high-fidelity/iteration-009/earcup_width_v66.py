import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v64.blend'));s=bpy.context.scene
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 group=[]
 for o in s.objects:
  if o.hide_render or not o.name.startswith(tag+' ') or o.type not in ('MESH','CURVE'):continue
  n=o.name.lower()
  if any(k in n for k in ('independent round earcup | ','refined rounded silver ','fine graphite edge on round silver housing','silver housing tiny countersunk accent')):group.append(o)
 assert len(group)>22
 C=Vector((sg*.059,-.017,.166));T=Matrix.Translation(C)@Matrix.Diagonal((1.14,1.,1.,1.))@Matrix.Translation(-C)
 def bbox():
  P=[o.matrix_world@Vector(v) for o in group if 'mount_' not in o.name for v in o.bound_box];return [[min(p[i] for p in P),max(p[i] for p in P)] for i in range(3)]
 before=bbox()
 for o in group:
  if 'mount_' in o.name:
   a=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8;d=T@a-a;M=o.matrix_world.copy();M.translation+=d;o.matrix_world=M
  else:o.matrix_world=T@o.matrix_world
 # Existing crown plates remain on headband and ear cup wire entry follows local nearest inner socket. Move only endpoint-near points.
 col=bpy.data.collections['03 Round headphones and crown decorative cables'];npts=0
 for o in col.objects:
  if o.hide_render or o.type!='CURVE' or o in group:continue
  if not any(k in o.name.lower() for k in ('headband wire','cable head','cable end','end grommet','red cable','decorative end')):continue
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3])
    if sg*p.x<.075 or sg*p.x>.155 or not .115<p.z<.22 or not -.065<p.y<.045:continue
    q=T@p;v.co=(*(inv@q),1);npts+=1
 stats[tag]={'independent_round_assembly_parts':len(group),'before_bounds':before,'after_bounds':bbox(),'local_cable_points_repositioned':npts}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v66-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v66.blend'),compress=True)
(R/'earcup-width-study-v66.json').write_text(json.dumps({'sides':stats,'scale_x_only':1.14,'side_diameter_preserved':True,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=36;s.render.filepath=str(R/'v66-portrait.png');bpy.ops.render.render(write_still=True)
