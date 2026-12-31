"""True fixed-camera near-neck CAD-like surface inspection, no source image projection."""
import bpy,os,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();v=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{v}.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character']
for o in list(char.all_objects):
 if o.type in ('MESH','CURVE'):
  pts=[o.matrix_world@Vector(p)for p in o.bound_box]
  if max(p.z for p in pts)<-.32 or min(p.z for p in pts)>.15:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix));o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return dict(name=o.name,pos=pos,target=target,power=power,size=size,color=color)
target=(0,-.03,-.018);lights=[adj('V30 key broad',(-.42,-.72,.31),target,26,.40,(1,.94,.88)),adj('V30 cyan-gray fill',(.46,-.68,.15),target,14,.42,(.91,.96,1)),adj('V30 warm edge',(.42,.45,.24),target,9,.35,(1,.65,.55)),adj('V30 cool strip',(-.5,.4,.13),target,8,.45,(.76,.87,1)),adj('V30 low level',(0,-.62,-.38),target,4,.40,(1,.94,.90)),adj('V30 rear neutral',(.55,.55,-.06),target,7,.5,(.88,.94,1))]
d=bpy.data.cameras.new(f'V{v} fixed collar study');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(.04,-.79,.012);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=123;d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.dof.use_dof=False;s.camera=o
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.render.resolution_x=900;s.render.resolution_y=680;s.cycles.samples=16;s.cycles.use_denoising=False;s.render.filepath=str(R/f'v{v}-collar-123mm-16spp.png')
(R/f'collar-camera-study-v{v}.json').write_text(json.dumps(dict(source=v,actual_lens_mm=123,samples=16,resolution=[900,680],lights=lights,target=target,disposable_render=True),indent=2));bpy.ops.render.render(write_still=True)
