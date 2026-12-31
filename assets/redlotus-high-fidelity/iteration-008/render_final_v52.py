import bpy
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v52.blend'));s=bpy.context.scene;s.cycles.use_denoising=False
# Same saved V52 geometry, materials, poses and six actual physical studio lights; switch only named camera.
for n in ('portrait','front','side','back'):
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 '+n.upper()+' '))
 if n=='portrait':s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=56
 else:s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48
 s.render.filepath=str(R/('v52-'+n+'.png'));bpy.ops.render.render(write_still=True)
