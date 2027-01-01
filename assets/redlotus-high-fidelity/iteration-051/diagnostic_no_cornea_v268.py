import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# Actual eye-only framing; same physical light setup as the fixed 165mm portraits.
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.33:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix))
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return {'name':o.name,'power':power,'size':size,'color':color,'position':pos}
lights=[
 adj('V30 key broad',(-.61,-1.12,.55),(0,-.035,.145),34,.76,(1,.94,.91)),
 adj('V30 cyan-gray fill',(.82,-1.08,.36),(0,-.030,.145),17,.92,(.94,.97,1.)),
 adj('V30 warm edge',(.36,.69,.62),(0,.01,.16),13,.69,(1.,.69,.63)),
 adj('V30 cool strip',(-.63,.50,.36),(0,.015,.15),7,.55,(.82,.91,1.)),
 adj('V30 low level',(0,-1.02,-.34),(0,-.02,.09),5,.73,(1.,.95,.94)),
 adj('V30 rear neutral',(.83,.98,.09),(0,.02,.12),7,.78,(.88,.94,1.))]
d=bpy.data.cameras.new('V'+ver+' actual eye detail lens');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.006,-1.,.172)
target=Vector((0,-.09,.166));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=240;d.dof.use_dof=False;s.camera=c
for o in list(char.all_objects):
 if o is not None and o.name.startswith('V244 native isolated') and 'outer cornea' in o.name:o.hide_render=True
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.render.resolution_x=960;s.render.resolution_y=540;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/f'diagnostic-v{ver}-no-cornea-240mm.png')
(R/f'diagnostic-no-cornea-study-v{ver}.json').write_text(json.dumps({'actual_source':ver,'actual_lens_mm':240,'actual_resolution':[960,540],'actual_samples':24,'actual_denoise':False,'actual_lights':lights,'same_camera_for_pair':True,'unmodified_master':True},indent=2))
bpy.ops.render.render(write_still=True)
