import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v122.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character'];h=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
for o in char.all_objects:
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.65:o.hide_render=True
for o in h.all_objects:
 if o is not None and o.type=='CURVE' and o.data.bevel_resolution>0:o.data.bevel_resolution=0
d=bpy.data.cameras.new('V122 real garment detail');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.45,-1.3,-.18);c.rotation_euler=(Vector((0,-.02,-.29))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.68;s.camera=c
s.render.resolution_x=780;s.render.resolution_y=870;s.cycles.samples=20;s.cycles.use_denoising=False;s.render.filepath=str(R/'v122-garment.png');bpy.ops.render.render(write_still=True)
