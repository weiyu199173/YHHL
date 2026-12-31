import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v149.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# Genuine same model close profile for comparison with original side head art; physical orthographic camera
# and original studio lights, no source pixels. Strictly out-of-frame lower objects omitted only in rendering.
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.40:o.hide_render=True
d=bpy.data.cameras.new('V149 genuine profile close inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.12,-.08,.140);target=Vector((0,-.012,.108));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.47;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=820;s.render.resolution_y=1000;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/'v149-profile-detail.png');bpy.ops.render.render(write_still=True)
