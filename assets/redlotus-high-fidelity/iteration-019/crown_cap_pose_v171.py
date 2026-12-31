import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v170.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables'];previous=json.loads((R/'crown-cap-study-v166.json').read_text())['sides'];stats={}
# Actual V167 portrait confirms new upper plate is visible, but source leans outward more.
# Rotate the actual six independent ornamental cap parts and existing real support pad as one
# around the actual inherited plaque anchor, preserving the real character's original band.
for sg,tag in [(1,'R'),(-1,'L')]:
 p=Vector(previous[tag]['actual_inherited_plaque_point']);group=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V166 independent')];assert len(group)==(7 if tag=='R' else 6)
 A=Matrix.Translation(p)@Matrix.Rotation(sg*math.radians(18),4,'Y')@Matrix.Translation(-p)
 for o in group:o.matrix_world=A@o.matrix_world
 stats[tag]={'actual_existing_separate_parts_reposed':len(group),'actual_inherited_pivot':list(p),'additional_actual_outward_tilt_deg':sg*18}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v171-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v171.blend'),compress=True);(R/'crown-cap-pose-study-v171.json').write_text(json.dumps({'actual_reposed_sides':stats,'old_round_earcup_and_band_preserved':True,'draft_not_accepted':True},indent=2))
