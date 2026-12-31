import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v41.blend'));s=bpy.context.scene
d=bpy.data.cameras.new('V41 final hand inspection');cam=bpy.data.objects.new('V41 final hand inspection',d);s.collection.objects.link(cam);cam.location=(-.27,-.9,-.613);cam.rotation_euler=(Vector((-.27,-.025,-.613))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.24
s.camera=cam;s.render.resolution_x=750;s.render.resolution_y=950;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath=str(R/'v41-hand.png');bpy.ops.render.render(write_still=True)
