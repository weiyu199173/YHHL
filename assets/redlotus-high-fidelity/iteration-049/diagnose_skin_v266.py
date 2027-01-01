"""Diagnostic render of actual native surface on same camera, emission-only.
No reference image inputs or saved changes to Blender master."""
import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ.get('RL_VERSION','265');bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene
body=bpy.data.objects['Continuous organic body and flexible suit']
char=bpy.data.collections['RED LOTUS • editable character']
for o in char.all_objects:
 if o is not None and o!=body:o.hide_render=True
m=body.data.materials[1].copy();body.data.materials[1]=m;nt=m.node_tree
p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');source=p.inputs['Base Color'].links[0].from_socket
raw=next(n.outputs['Color']for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='young_lightskinned_female_diffuse3.png')
em=nt.nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1;nt.links.new(em.outputs[0],out.inputs['Surface'])
d=bpy.data.cameras.new('Diagnostic actual face 125mm');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.20,.156);target=Vector((0,-.012,.162));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=125;d.dof.use_dof=False;s.camera=c
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1;s.render.resolution_x=780;s.render.resolution_y=960;s.cycles.samples=2;s.cycles.use_denoising=False
for tag,src in ([('atlas',raw),('shader',source)] if ver=='265' else [('shader',source)]):
 nt.links.new(src,em.inputs['Color']);s.render.filepath=str(R/f'v{ver}-actual-basecolor-{tag}-emission.png');bpy.ops.render.render(write_still=True)
