import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v256.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# An actual alternative physical camera/studio lighting test of the exact V256 shape,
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
d=bpy.data.cameras.new('V256 physical soft portrait lens');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.018,-1.20,.154)
target=Vector((0,-.035,.132));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=165
d.dof.use_dof=True;d.dof.focus_distance=(Vector((0,-.100,.165))-c.location).length;d.dof.aperture_fstop=7.1;s.camera=c
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
# Paired intervention: the same actual source, camera, seed, materials, and optional
# native shape key off vs on. Crop is renderer-native and contains the lip/philtrum.
s.render.resolution_x=800;s.render.resolution_y=960;s.cycles.samples=32;s.cycles.use_denoising=False;s.cycles.seed=17
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.31;s.render.border_max_x=.69;s.render.border_min_y=.25;s.render.border_max_y=.42
key=bpy.data.objects["Continuous organic body and flexible suit"].data.shape_keys.key_blocks["V256 • independent oral anatomy and philtrum relief"]
for value,label in [(0.,"off"),(1.,"on")]:
 key.value=value;bpy.context.view_layer.update()
 s.render.filepath=str(R/f"v256-oral-32spp-{label}.png")
 bpy.ops.render.render(write_still=True)
(R/"oral-pair-camera-study-v256.json").write_text(json.dumps({"source":"V256 render copy","intervention":key.name,"values":[0.,1.],"identical_camera":True,"lens_mm":d.lens,"identical_lights":lights,"seed":17,"samples":32,"render_border":[.31,.69,.25,.42],"full_frame_resolution":[800,960],"actual_renderer_crop":True},indent=2))
