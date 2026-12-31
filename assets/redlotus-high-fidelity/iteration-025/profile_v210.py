import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v210.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.44:o.hide_render=True
d=bpy.data.cameras.new('V173 actual wider profile close');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.35,-.025,.11);t=Vector((0,.052,.105));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.60;s.camera=c;d.dof.use_dof=False
s.render.resolution_x=720;s.render.resolution_y=850;s.cycles.samples=18;s.cycles.use_denoising=False;s.render.filepath=str(R/'v210-profile-detail.png');bpy.ops.render.render(write_still=True)

