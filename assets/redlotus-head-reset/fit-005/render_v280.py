import bpy
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-005';bpy.ops.wm.open_mainfile(filepath=str(D/'V280-orbital-wall-repair-editable.blend'))
s=next(s for s in bpy.data.scenes if s.name.startswith('A05 |'));bpy.context.window.scene=s
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)>200000);k=h.data.shape_keys.key_blocks[-1]
c=s.camera;c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36;c.data.dof.use_dof=False;t=Vector((0,-.014,-.040));c.location=t+Vector((-.20,-.59,.015));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.seed=13;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
for label,value in [('source',0),('repaired',1)]:
 k.value=value;bpy.context.view_layer.update();s.render.filepath=str(D/('V280-'+label+'-105mm.png'));bpy.ops.render.render(write_still=True)
