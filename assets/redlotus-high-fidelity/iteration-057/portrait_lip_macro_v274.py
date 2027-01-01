import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v274.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# An actual alternative physical camera/studio lighting test of the exact V274 shape,
# not a synthetic replacement face or paintover. Master and original orthographic
# camera/light inventory stay unchanged. User explicitly wants realistic near interaction.
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.33:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix))
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return {'name':o.name,'power':power,'size':size,'color':color,'position':pos}
lights=[
 adj('V30 key broad',(-.62,-.80,.49),(0,-.035,.145),38,.62,(1,.91,.86)),
 adj('V30 cyan-gray fill',(.72,-.85,.27),(0,-.030,.145),14,.90,(.94,.97,1.)),
 adj('V30 warm edge',(.56,.41,.59),(0,.01,.16),17,.52,(1.,.69,.63)),
 adj('V30 cool strip',(.55,-.45,.36),(0,.015,.15),6,.65,(.82,.91,1.)),
 adj('V30 low level',(0,-1.02,-.34),(0,-.02,.09),3,.73,(1.,.95,.94)),
 adj('V30 rear neutral',(.83,.98,.09),(0,.02,.12),7,.78,(.88,.94,1.))]
# Physical camera perspective close portrait. Moderate focal length and soft, subtle DOF.
d=bpy.data.cameras.new('V274 frontal portrait 125mm');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.0,-1.20,.156)
target=Vector((0,-.012,.162));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=125
d.dof.use_dof=True;d.dof.focus_distance=(Vector((0,-.100,.165))-c.location).length;d.dof.aperture_fstop=8;s.camera=c
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.render.resolution_x=1560;s.render.resolution_y=1920;s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=.34;s.render.border_max_x=.66;s.render.border_min_y=.175;s.render.border_max_y=.395;s.cycles.samples=64;s.cycles.use_denoising=False;s.render.filepath=str(R/'v274-lip-macro-125mm-64spp.png')
(R/'lip-macro-camera-study-v274.json').write_text(json.dumps({'actual_lights':lights,'actual_perspective_lens_mm':d.lens,'actual_focus_distance_m':d.dof.focus_distance,'actual_fstop':d.dof.aperture_fstop,'actual_source_master':'V274','geometry_material_and_master_unchanged':True,'purpose':'alternative physical lighting and framing study, not geometry proof','draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
