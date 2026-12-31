import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();m=bpy.data.materials['Separate organic eyes'];nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket
d=N['Math.001'];assert d.operation=='MINIMUM'
# Native eye atlas has two iris centers and actual radial distance measured by the existing V198 graph.
# Keep pupil and the complete annular iris intact; apply smooth reduction only outside iris boundary.
mask=N.new('ShaderNodeMapRange');mask.name='V238 actual native UV sclera mask';mask.interpolation_type='SMOOTHERSTEP';mask.clamp=True
mask.inputs['From Min'].default_value=.121;mask.inputs['From Max'].default_value=.172;mask.inputs['To Min'].default_value=0.;mask.inputs['To Max'].default_value=1.
L.new(d.outputs[0],mask.inputs['Value'])
mul=N.new('ShaderNodeMixRGB');mul.name='V238 neutral warm sclera translucency color';mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(.72,.70,.68,1)
L.new(src,mul.inputs[1])
mix=N.new('ShaderNodeMixRGB');mix.name='V238 preserve native iris and pupil physically';mix.blend_type='MIX'
L.new(mask.outputs['Result'],mix.inputs[0]);L.new(src,mix.inputs[1]);L.new(mul.outputs[0],mix.inputs[2])
for lk in list(p.inputs['Base Color'].links):L.remove(lk)
L.new(mix.outputs[0],p.inputs['Base Color'])
info={'parent':'V237','physical_eye_shader_only':True,'actual_existing_radial_distance_node':d.name,'iris_radius_protection':.121,'full_sclera_factor_distance':.172,'sclera_multiplier':[.72,.70,.68],'all_original_geometry_unchanged':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v238.blend'),compress=True);(R/'sclera-study-v238.json').write_text(json.dumps(info,indent=2));print(info)
