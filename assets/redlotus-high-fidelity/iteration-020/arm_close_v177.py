import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v177.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# True orthographic local arm crop; strictly out-of-crop components omitted only in disposable copy.
for o in list(char.all_objects):
 if o is None or o.type not in ('MESH','CURVE'):continue
 P=[o.matrix_world@Vector(v) for v in o.bound_box]
 if min(p.z for p in P)>.02 or max(p.z for p in P)<-.84:o.hide_render=True
d=bpy.data.cameras.new('V177 true arm close');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(1.42,-.027,-.437);t=Vector((.25,-.027,-.437));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.50;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=720;s.render.resolution_y=850;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/'v177-arm-detail.png');bpy.ops.render.render(write_still=True)
