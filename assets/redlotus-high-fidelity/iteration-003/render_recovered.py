import bpy
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v1.blend'));s=bpy.context.scene;cam=s.camera;s.cycles.use_denoising=False
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.08,-.90,.20),(0,-.03,.13))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.07,.17))).length;cam.data.dof.aperture_fstop=6.3;s.render.resolution_x=1100;s.render.resolution_y=1300
 s.cycles.samples=48;s.render.filepath=str(R/('recovered-'+name+'.png'));bpy.ops.render.render(write_still=True)
