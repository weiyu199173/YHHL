import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v120r.blend'));s=bpy.context.scene
# Actual knees close-up only: temporarily hide upper objects strictly outside the crop, never save changes.
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 if min((o.matrix_world@Vector(v)).z for v in o.bound_box)>-.68:o.hide_render=True
d=bpy.data.cameras.new('V120R actual knee close comparison');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.20,1.1,-.91);c.rotation_euler=(Vector((0,.03,-1.015))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.52;s.camera=c;s.render.resolution_x=800;s.render.resolution_y=900;s.cycles.samples=30;s.cycles.use_denoising=False;s.render.filepath=str(R/'v120r-knees.png');bpy.ops.render.render(write_still=True)
