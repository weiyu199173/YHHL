import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v111.blend'));s=bpy.context.scene
d=bpy.data.cameras.new('V111 true rear hairstyle inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.12,1.18,.13);cam.rotation_euler=(Vector((0,.035,.065))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.66;s.camera=cam;s.render.resolution_x=740;s.render.resolution_y=850;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/'v111-hair.png');bpy.ops.render.render(write_still=True)
