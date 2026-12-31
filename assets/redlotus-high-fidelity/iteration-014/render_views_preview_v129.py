import bpy,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v129.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
assert len(char.all_objects)==1493 and all(not o.hide_render for o in char.all_objects)
name=os.environ['RL_VIEW'];assert name in ('portrait','front','side','back')
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 '+name.upper()+' '))
if name=='portrait':
 # Genuine close-up at original path/cross-section settings. Only strictly out-of-crop lower objects excluded.
 for o in list(char.all_objects):
  if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.25:o.hide_render=True
 s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=36
else:
 # Cloud-memory rendering preview: retain EVERY original hair path but lower circular tessellation only at render time.
 # Full editable packed master never modified. No visible character object hidden.
 num=0
 for o in list(hair.all_objects):
  if o is not None and o.type=='CURVE' and not o.hide_render and o.data.bevel_resolution>0:
   o.data.bevel_resolution=0;num+=1
 assert all(not o.hide_render for o in char.all_objects)
 print('Render-only hair cross-section reduced; actual visible curve objects adjusted:',num)
 s.render.resolution_x=1000;s.render.resolution_y=1450;s.cycles.samples=36
s.render.filepath=str(R/('v129-'+name+'.png'));bpy.ops.render.render(write_still=True)
