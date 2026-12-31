import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v113.blend'));s=bpy.context.scene
# Actual upper-back close-up only; temporarily hide genuinely out-of-crop lower details to lower memory.
# Do not save changes to the master. The complete character remains intact for final full-body renders.
n=0
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render or not hasattr(o,'bound_box'):continue
 P=[o.matrix_world@Vector(v) for v in o.bound_box]
 if max(p.z for p in P)<-.48:o.hide_render=True;n+=1
print('Only out-of-crop lower object count:',n)
d=bpy.data.cameras.new('V113 actual rear hairstyle inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.12,1.18,.13);cam.rotation_euler=(Vector((0,.035,.065))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.66;s.camera=cam;s.render.resolution_x=740;s.render.resolution_y=850;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/'v113-hair.png');bpy.ops.render.render(write_still=True)
