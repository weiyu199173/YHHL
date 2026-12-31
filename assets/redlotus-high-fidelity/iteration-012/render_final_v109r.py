import bpy
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v109r.blend'));s=bpy.context.scene
# Same saved editable V95 model, cameras and actual physical lights. Cycles higher sampling for clean reviews,
# not composited reference images, not a texture replacement, no geometry changes at render time.
s.cycles.use_denoising=False
for n in ('portrait','front','side','back'):
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 '+n.upper()+' '))
 if n=='portrait':s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=64
 else:s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48
 s.render.filepath=str(R/('v109r-'+n+'.png'));bpy.ops.render.render(write_still=True)
