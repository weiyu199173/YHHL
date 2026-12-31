import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v41.blend'));s=bpy.context.scene
# Compare close reference against actual front and profile. The source rounded silver ear enclosure reads taller
# and fuller than V41. Grow the entire existing independently authored circular assembly in its diameter plane,
# preserving round geometry, not converting it into a rectangular headset. Only experimental until real render.
parts={};bounds={}
for sg,tag in [(1,'R'),(-1,'L')]:
 C=Vector((sg*.091,-.017,.166));scale=Matrix.Translation(C)@Matrix.Diagonal((1.0,1.17,1.19,1))@Matrix.Translation(-C)
 objs=[]
 for o in s.objects:
  if o.hide_render or not o.name.startswith(tag+' ') or o.type not in ('MESH','CURVE'):continue
  n=o.name.lower()
  if 'independent round earcup | ' in n or 'refined rounded silver ' in n or 'fine graphite edge on round silver housing' in n or 'silver housing tiny countersunk accent' in n:
   objs.append(o)
 assert len(objs)>22
 def bbox(OO):
  P=[o.matrix_world@Vector(v) for o in OO if 'mount_' not in o.name for v in o.bound_box]
  return [[round(min(p[i] for p in P),5),round(max(p[i] for p in P),5)] for i in range(3)]
 before=bbox(objs)
 for o in objs:
  if 'mount_' in o.name:
   # Maintain old top visual bracket connection, shift rather than enlarge its shape.
   o.location.z+=.008
  else:o.matrix_world=scale@o.matrix_world
 after=bbox(objs);parts[tag]=len(objs);bounds[tag]={'before_xyz':before,'after_xyz':after}
# Old original components/previous versions remain hidden. Same camera and physical lights.
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v42-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v42.blend'),compress=True)
(R/'earcup-study-v42.json').write_text(json.dumps({'actual_existing_round_assembly_objects':parts,'revised_diameter_plane_scale':[1.17,1.19],'bounds':bounds,'comparative_source_limit':'artwork close and full-body perspectives differ; not a 3D scan or visual acceptance','draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.render.filepath=str(R/'v42-portrait.png');bpy.ops.render.render(write_still=True)
