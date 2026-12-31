"""Fixed real upper-body studio camera for comparing editable hard-surface armor."""
import bpy,os,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();v=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{v}.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character']
# Only geometrically out-of-crop lower limbs are hidden in this disposable render.
for o in list(char.all_objects):
 if o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.72:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix));o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return dict(name=o.name,pos=pos,target=target,power=power,size=size,color=color)
lights=[adj('V30 key broad',(-.95,-1.5,.90),(0,-.02,-.15),105,1.0,(1,.93,.88)),adj('V30 cyan-gray fill',(1.0,-1.35,.40),(0,-.04,-.12),50,.9,(.92,.97,1)),adj('V30 warm edge',(.6,.70,.65),(0,.03,-.10),48,.65,(1,.57,.48)),adj('V30 cool strip',(-.75,.60,.42),(0,.03,-.12),35,.65,(.72,.87,1)),adj('V30 low level',(0,-1.45,-.58),(0,-.03,-.20),8,.75,(1,.92,.88)),adj('V30 rear neutral',(.85,.95,.1),(0,.03,-.20),12,.9,(.88,.95,1))]
d=bpy.data.cameras.new(f'V{v} fixed upper-body 84mm');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(.34,-1.85,.095);target=Vector((0,-.015,-.16));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=84;d.dof.use_dof=False;s.camera=o
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.render.resolution_x=780;s.render.resolution_y=960;s.cycles.samples=16;s.cycles.use_denoising=False
s.render.filepath=str(R/f'v{v}-upperbody-84mm-16spp.png')
(R/f'upperbody-camera-study-v{v}.json').write_text(json.dumps(dict(source=v,actual_lens_mm=84,samples=16,resolution=[780,960],camera_location=list(o.location),target=list(target),lights=lights,disposable_render=True),indent=2))
bpy.ops.render.render(write_still=True)
