import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v214.blend'))
m=bpy.data.materials['V214 optical cornea • existing outer shell'];n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
t=n.new('ShaderNodeBsdfTransparent');t.inputs['Color'].default_value=(1,1,1,1)
g=n.new('ShaderNodeBsdfGlossy');g.inputs['Color'].default_value=(1,1,1,1);g.inputs['Roughness'].default_value=.10
f=n.new('ShaderNodeFresnel');f.inputs['IOR'].default_value=1.376
c=n.new('ShaderNodeMath');c.operation='MINIMUM';c.inputs[1].default_value=.22;l.new(f.outputs['Fac'],c.inputs[0])
mix=n.new('ShaderNodeMixShader');l.new(c.outputs[0],mix.inputs[0]);l.new(t.outputs[0],mix.inputs[1]);l.new(g.outputs[0],mix.inputs[2])
out=n.new('ShaderNodeOutputMaterial');l.new(mix.outputs[0],out.inputs['Surface'])
m.name='V215 thin optical cornea • bounded Fresnel reflection'
eye=bpy.data.objects['Separate organic eyes'];assert len(eye.data.vertices)==1064
assert sum(p.material_index==len(eye.data.materials)-1 for p in eye.data.polygons)==490
body=bpy.data.objects['Continuous organic body and flexible suit'];assert len(body.data.shape_keys.key_blocks)==35
info={'parent':'V214','reason':'full refractive layer produced conspicuous noisy eye highlights in actual V214 rendering; retain original optical shell and test thin surface approximation without volume refraction','actual_outer_faces':490,'inner_faces':530,'IOR':1.376,'glossy_roughness':.10,'reflection_limit':.22,'thin_transparent_approximation_not_physical_refraction':True,'packed_images_sha256':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'not_visual_acceptance':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v215.blend'),compress=True)
(R/'cornea-study-v215.json').write_text(json.dumps(info,indent=2))
