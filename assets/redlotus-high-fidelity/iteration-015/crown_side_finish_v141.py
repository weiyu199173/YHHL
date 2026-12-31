import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v140.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
def points(o):return [o.matrix_world@Vector(v) for v in o.bound_box]
stats={}
# Actual side view V136 showed the compact round ear housing and silver crescent exposed, but its material
# too gray and raised crown plaques too boxy. Tilt the previous nine-part Bob group as one, flatten only
# depth, keep original independent mount parts. No changes to core earcup or source head morphology.
for sg,tag in [(1,'R'),(-1,'L')]:
 group=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V74R new upper layered crown plate | ')]
 assert len(group)==9
 P=[q for o in group for q in points(o)];C=sum(P,Vector())/len(P);D=Vector((0,.0018,-.0018))
 A=Matrix.Translation(C+D)@Matrix.Rotation(math.radians(-14),4,'X')@Matrix.Diagonal((1,.86,1,1))@Matrix.Translation(-C)
 for o in group:o.matrix_world=A@o.matrix_world
 # Physical satin color and optical roughness on the real existing outer silver crescent, with copied
 # material so old visual assets remain untouched.
 names=[]
 for o in col.objects:
  if o.hide_render or o.type!='MESH' or not o.name.startswith(tag+' '):continue
  if not any(k in o.name for k in ('V90 actual fitted side silver crescent surface','independent round earcup | silver_crescent','independent round earcup | rear matching silver_crescent')):continue
  if 'edge' in o.name:continue
  for i,m in enumerate(o.data.materials):
   if not m or not m.use_nodes:continue
   mn=m.copy();mn.name='V141 brighter satin visible side '+m.name;o.data.materials[i]=mn;b=mn.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.63,.69,.73,1);b.inputs['Metallic'].default_value=.68;b.inputs['Roughness'].default_value=.31;names.append(o.name)
 stats[tag]={'actual_previous_Bob_parts_reposed':len(group),'world_rearward_tilt_deg':14,'depth_scale':.86,'actual_silver_surface_material_updates':names}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v141-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v141.blend'),compress=True)
(R/'crown-side-finish-study-v141.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
