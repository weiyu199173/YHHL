import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v157.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.90:o.hide_render=True
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
for o in list(hair.all_objects):
 if o is not None and o.type=='CURVE' and o.data.bevel_resolution>0:o.data.bevel_resolution=0
d=bpy.data.cameras.new('V157 true torso crop inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-2.10,-.30);t=Vector((0,0,-.30));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.91;s.camera=c
s.render.resolution_x=850;s.render.resolution_y=1000;s.cycles.samples=20;s.cycles.use_denoising=False;s.render.filepath=str(R/'v157-torso-detail.png');bpy.ops.render.render(write_still=True)
