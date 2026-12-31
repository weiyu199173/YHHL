import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ.get('RL_VERSION','v227');bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-{ver}.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# An actual alternative physical camera/studio lighting test of the exact V227 shape,
# not a synthetic replacement face or paintover. Master and original orthographic
# camera/light inventory stay unchanged. User explicitly wants realistic near interaction.
for o in list(char.all_objects):
 if o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.33:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix))
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return {'name':o.name,'power':power,'size':size,'color':color,'position':pos}
lights=[
 adj('V30 key broad',(-.61,-1.12,.55),(0,-.035,.145),34,.76,(1,.94,.91)),
 adj('V30 cyan-gray fill',(.82,-1.08,.36),(0,-.030,.145),17,.92,(.94,.97,1.)),
 adj('V30 warm edge',(.36,.69,.62),(0,.01,.16),13,.69,(1.,.69,.63)),
 adj('V30 cool strip',(-.63,.50,.36),(0,.015,.15),7,.55,(.82,.91,1.)),
 adj('V30 low level',(0,-1.02,-.34),(0,-.02,.09),5,.73,(1.,.95,.94)),
 adj('V30 rear neutral',(.83,.98,.09),(0,.02,.12),7,.78,(.88,.94,1.))]
# Physical camera perspective close portrait. Moderate focal length and soft, subtle DOF.
d=bpy.data.cameras.new('V227 physical soft portrait lens');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(1.05,-.20,.15)
target=Vector((0,-.015,.115));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=105
d.dof.use_dof=False;d.dof.focus_distance=(Vector((0,-.100,.165))-c.location).length;d.dof.aperture_fstop=7.1;s.camera=c
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.render.resolution_x=720;s.render.resolution_y=864;s.cycles.samples=24;s.cycles.use_denoising=False;s.render.filepath=str(R/f'{ver}-profile-105mm-24spp.png')
(R/f'{ver}-profile-study.json').write_text(json.dumps({'actual_lights':lights,'actual_perspective_lens_mm':d.lens,'actual_focus_distance_m':d.dof.focus_distance,'actual_fstop':d.dof.aperture_fstop,'actual_source_master':ver,'geometry_material_and_master_unchanged':True,'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
