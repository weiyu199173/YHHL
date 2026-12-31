import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v129.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
def points(ob):return [ob.matrix_world@Vector(v) for v in ob.bound_box]
stats={}
# Source close-up has raised, asymmetric silver plaques that remain visible above the thick swept hair.
# Repose the existing original Bob nine-piece assemblies as coherent groups, not new arbitrary geometry.
for sg,tag in [(1,'R'),(-1,'L')]:
 group=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V74R new upper layered crown plate | ')]
 assert len(group)==9
 P=[p for o in group for p in points(o)];C=sum(P,Vector())/len(P)
 radial=Vector((sg*.46,0,.89)).normalized()
 # Slightly larger plates, tipped outward, maintain common center and original decorative assembly.
 turn=Matrix.Rotation(math.radians(sg*8),4,'Y');S=Matrix.Diagonal((1.11,1.08,1.12,1));shift=radial*.0045+Vector((0,-.002,0))
 T=Matrix.Translation(C+shift)@turn@S@Matrix.Translation(-C)
 for o in group:o.matrix_world=T@o.matrix_world
 bpy.context.view_layer.update();Q=[p for o in group for p in points(o)]
 stats[tag]={'existing_independent_Bob_parts':len(group),'center_shift_mm':shift.length*1000,'outward_turn_deg':sg*8,'relative_group_scale':[1.11,1.08,1.12],'old_max_z':max(p.z for p in P),'new_max_z':max(p.z for p in Q)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v131-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v131.blend'),compress=True)
(R/'crown-silhouette-study-v131.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
