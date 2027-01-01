"""Actual Blender dense direct-sculpt trial renders, same source, camera,
lighting and material. No private art or new textures."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-004'
bpy.ops.wm.open_mainfile(filepath=str(D/'V279-dense-source-work.blend'))
s=bpy.data.scenes['A05 | V279 dense source surface'];bpy.context.window.scene=s
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==235537)
p=np.array([v.co[:]for v in h.data.vertices],dtype=np.float32)
c=s.camera;c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36;c.data.dof.use_dof=False
s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.resolution_x=800;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
target=Vector((0,-.014,-.040));c.location=target+Vector((-.20,-.59,.015));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
for label in ['soft_anatomy','soft_neutral_seam','soft_reference_curve']:
 v=p if label=='source'else np.load(D/(label+'-dense-sculpt.npz'))['vertices']
 h.data.vertices.foreach_set('co',v.ravel());h.data.update();bpy.context.view_layer.update()
 s.render.filepath=str(D/(label+'-105mm.png'));bpy.ops.render.render(write_still=True);print('RENDERED',label,'105mm',flush=True)
# Macro actual geometry, source and strong/defined, same physical lighting.
# Orthographic framing ensures identical skin positions and no focus blur.
s.render.resolution_x=860;s.render.resolution_y=550
for group,target,ortho in [('eyes',Vector((0,-.006,.007)),.105),('lips',Vector((0,-.023,-.068)),.064)]:
 c.data.type='ORTHO';c.data.ortho_scale=ortho;c.location=target+Vector((0,-1.25,.018));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 for label in ['soft_neutral_seam','soft_reference_curve']:
  v=p if label=='source'else np.load(D/(label+'-dense-sculpt.npz'))['vertices']
  h.data.vertices.foreach_set('co',v.ravel());h.data.update();bpy.context.view_layer.update();s.render.filepath=str(D/(label+'-macro-'+group+'.png'));bpy.ops.render.render(write_still=True);print('RENDERED',label,group,flush=True)
