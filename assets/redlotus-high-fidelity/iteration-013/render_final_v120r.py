import bpy,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd()
# The private transient copy has ONLY the previously archived hidden objects omitted by prepare_render_copy_v120r.py.
# Every visible character mesh/curve and all original cameras/lights are identical to the packed V120R source.
bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v120r.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character'];assert len(char.all_objects)==1486 and all(not o.hide_render for o in char.all_objects)
name=os.environ['RL_VIEW'];assert name in ('portrait','front','side','back')
s.cycles.use_denoising=False;s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 '+name.upper()+' '))
if name=='portrait':
 # Complete visible crop unchanged. Only lower objects strictly outside this close-up are culled.
 for o in char.all_objects:
  if o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.45:o.hide_render=True
 s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40
else:
 assert all(not o.hide_render for o in char.all_objects)
 s.render.resolution_x=1000;s.render.resolution_y=1450;s.cycles.samples=36
s.render.filepath=str(R/('v120r-'+name+'.png'));bpy.ops.render.render(write_still=True)
