import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v116.blend'));s=bpy.context.scene
# Actual inspection close-up only. Lower objects completely outside this close-up are temporarily excluded from render
# for memory, no change saved, no face or nearby geometry hidden.
n=0
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 if max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.25:o.hide_render=True;n+=1
print('Out of crop lower objects:',n)
d=bpy.data.cameras.new('V116 straight frontal face actual inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=840;s.render.resolution_y=840;s.cycles.samples=30;s.cycles.use_denoising=False;s.render.filepath=str(R/'v116-face.png');bpy.ops.render.render(write_still=True)
