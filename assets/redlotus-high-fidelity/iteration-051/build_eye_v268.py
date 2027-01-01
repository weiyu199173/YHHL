"""V268: independently editable native iris and cornea material corrections.
No image drawn from the reference. Preserve all 4 mesh geometry, old materials and all prior packed images."""
import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v267.blend'))
char=bpy.data.collections['RED LOTUS • editable character']
inner=bpy.data.materials['V246 native iris radial microstructure'];outer=bpy.data.materials['V245 independent native cornea • refractive layer']
inner.use_fake_user=True;outer.use_fake_user=True
i=inner.copy();i.name='V268 neutral iris • preserved native radial pigment';i.use_fake_user=True
c=outer.copy();c.name='V268 unified restrained corneal reflection';c.use_fake_user=True
n=i.node_tree.nodes;l=i.node_tree.links
p=n['Principled BSDF'];previous=p.inputs['Base Color'].links[0].from_socket
mask=n['V246 protector pupil and sclera'].outputs[0]
# A luminance-preserving blended iris color, blue-gray relative to red-brown, using existing UV annular mask.
h=n.new('ShaderNodeHueSaturation');h.name='V268 subdued iris saturation';h.inputs['Saturation'].default_value=.46;h.inputs['Value'].default_value=.76;l.new(previous,h.inputs['Color'])
mult=n.new('ShaderNodeMixRGB');mult.name='V268 cool neutral iris tone';mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;mult.inputs[2].default_value=(.88,1.00,1.08,1.0);l.new(h.outputs[0],mult.inputs[1])
mix=n.new('ShaderNodeMixRGB');mix.name='V268 preserve pupil and sclera outside native annulus';mix.blend_type='MIX';l.new(mask,mix.inputs[0]);l.new(previous,mix.inputs[1]);l.new(mult.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
# Inner globe no longer forms a separate glossy coat under the real outer cornea.
p.inputs['Specular IOR Level'].default_value=.012
p.inputs['Coat Weight'].default_value=0.
n['Map Range.002'].inputs['To Min'].default_value=.39
n['Map Range.002'].inputs['To Max'].default_value=.32
cn=c.node_tree.nodes
cn['Glossy BSDF'].inputs['Roughness'].default_value=.13
cn['Math'].inputs[0].default_value=.050
cn['V245 actual dielectric corneal refraction'].inputs['Roughness'].default_value=.06
cn['V247 subdued thin corneal refraction'].inputs[0].default_value=.018
# Center-facing Fresnel is below cap, so merely reducing the grazing cap did not remove the large bright patches.
# Scale the reflected lobe itself, maintaining one smooth wet highlight rather than erasing corneal geometry.
cl=c.node_tree.links
atten=cn.new('ShaderNodeMath');atten.name='V268 moderated outer Fresnel lobe';atten.operation='MULTIPLY';atten.inputs[1].default_value=.38
cl.new(cn['Math'].outputs[0],atten.inputs[0]);cl.new(atten.outputs[0],cn['Mix Shader'].inputs[0])
objs=[o for o in char.all_objects if o.name.startswith('V244 native isolated')];assert len(objs)==4
for o in objs:
 assert len(o.data.materials)==1
 o.data.materials[0]=i if 'inner globe' in o.name else c
info={'source':'V267','target':'V268','actual_objects':[{'name':o.name,'vertices':len(o.data.vertices),'faces':len(o.data.polygons),'uv':list(o.data.uv_layers.keys()),'material':o.data.materials[0].name} for o in objs],
      'old_materials_retained':[inner.name,outer.name],'actual_iris_color':'original native radial shader mixed only within actual iris UV annulus; saturation 0.46, value .76, neutral RGB scale .88/1/1.08; pupil and sclera unchanged in color graph',
      'inner_specular':[.045,.012],'inner_coat':[.025,0],'inner_roughness':[.31,.235,.39,.32],'outer_glossy_roughness':[.16,.13],'outer_Fresnel_cap':[.085,.05],'outer_Fresnel_lobe_multiplier':.38,'outer_refraction_roughness':[.035,.06],'outer_refraction_mix':[.18,.018],
      'scope':'real native material response correction, not optical simulation of entire human eye; original geometry untouched; no new textures'}
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v268.blend'),compress=True)
(R/'eye-optics-study-v268.json').write_text(json.dumps(info,indent=2))
