import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v212.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.50:o.hide_render=True
d=bpy.data.cameras.new('V192 actual rear upper detail');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.02,1.45,.08);target=Vector((0,.055,.065));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.63;s.camera=c
s.render.resolution_x=720;s.render.resolution_y=850;s.cycles.samples=20;s.cycles.use_denoising=False;s.render.filepath=str(R/'v212-rear-detail.png');bpy.ops.render.render(write_still=True)

