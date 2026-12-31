import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();src=bpy.data.materials['V215 thin optical cornea • bounded Fresnel reflection'];m=src.copy();m.name='V245 independent native cornea • refractive layer'
nt=m.node_tree;N=nt.nodes;L=nt.links;out=next(n for n in N if n.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
glas=N.new('ShaderNodeBsdfGlass');glas.name='V245 actual dielectric corneal refraction';glas.inputs['Color'].default_value=(1,1,1,1);glas.inputs['Roughness'].default_value=.035;glas.inputs['IOR'].default_value=1.336
mix=N.new('ShaderNodeMixShader');mix.name='V245 controlled thin corneal refraction';mix.inputs[0].default_value=.38
L.new(original,mix.inputs[1]);L.new(glas.outputs[0],mix.inputs[2])
for k in list(out.inputs['Surface'].links):L.remove(k)
L.new(mix.outputs[0],out.inputs['Surface'])
objs=[bpy.data.objects['V244 native isolated '+s+' outer cornea']for s in ['L','R']]
for o in objs:o.data.materials[0]=m
info={'parent':'V244','actual_independent_cornea_objects_changed':[o.name for o in objs],'actual_clear_shell_geometry_unchanged':True,'original_cornea_material_preserved':src.name,'actual_material':m.name,'dielectric_IOR':1.336,'roughness':.035,'physical_refraction_blend':.38,'not_measured_human_optical_calibration':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v245.blend'),compress=True);(R/'corneal-refraction-study-v245.json').write_text(json.dumps(info,indent=2));print(info)
