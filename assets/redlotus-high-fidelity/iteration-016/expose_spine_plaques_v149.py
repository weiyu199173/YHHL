import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v148.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Actual V145 rear render and V148 ray tracing proved old V9 individual raised vertebra/bright insets
# were obscuring the newly fitted dark Bob plaque geometry. Retain them as recoverable old studies, not
# visible duplicates. Keep all other actual side rails, backing and blue upper medallion untouched.
old=[o for o in s.objects if not o.hide_render and o.name.startswith(('Individually fitted black spine vertebra','Spine vertebra bright inset','Tiny spine fastener'))]
assert len(old)>40,len(old)
for o in old:hide(o)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
rows=json.loads((R/'spine-ornament-study-v143.json').read_text())['actual_rows']
stats={}
for i,row in enumerate(rows):
 p=Vector(row['actual_anchor']);prefix='V143 independent rear spine decorative plaque %02d | '%i;g=[o for o in s.objects if not o.hide_render and o.name.startswith(prefix)];assert len(g)==6
 ok,loc,n,idx,o,M=s.ray_cast(dg,Vector((0,1,p.z)),Vector((0,-1,0)))
 # Ensure the actual new plaque is the visible center hit, not merely present in the file.
 shift=0
 if ok and not o.name.startswith(prefix):
  ymax=max((ob.matrix_world@Vector(v)).y for ob in g for v in ob.bound_box)
  if loc.y>=ymax-.0006:
   shift=loc.y-ymax+.0020
   assert 0<=shift<.024,(i,shift,o.name)
   for ob in g:
    M=ob.matrix_world.copy();M.translation.y+=shift;ob.matrix_world=M
   bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 ok,loc,n,idx,o,M=s.ray_cast(dg,Vector((0,1,p.z)),Vector((0,-1,0)))
 stats[str(i)]={'center_hit_name':o.name if ok else None,'new_plaque_visible_at_actual_center':bool(ok and o.name.startswith(prefix)),'extra_y_shift_mm':shift*1000}
assert sum(x['new_plaque_visible_at_actual_center'] for x in stats.values())>=12,stats
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v149-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v149.blend'),compress=True)
(R/'exposed-spine-study-v149.json').write_text(json.dumps({'actual_duplicate_old_v9_parts_archived':len(old),'actual_center_visibility_checks':stats,'source_blue_core_and_side_harness_unchanged':True,'draft_not_accepted':True},indent=2))
