# Local orthographic face study only. No external recognition, external network, or projection of source images.
# It preserves the exact packed V84 character master; the generated render allows manual visual alignment.
import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v84.blend'));s=bpy.context.scene
d=bpy.data.cameras.new('V85 actual frontal face proportion study');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=900;s.render.resolution_y=900;s.cycles.samples=36;s.cycles.use_denoising=False;s.render.filepath=str(R/'v85-frontal-face-study.png');bpy.ops.render.render(write_still=True)
