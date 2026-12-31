import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v136.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.22:o.hide_render=True
d=bpy.data.cameras.new('V136 actual side head inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(1.18,-.025,.17);c.rotation_euler=(Vector((0,0,.17))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.34;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=820;s.render.resolution_y=820;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/'v136-side-ear.png');bpy.ops.render.render(write_still=True)
