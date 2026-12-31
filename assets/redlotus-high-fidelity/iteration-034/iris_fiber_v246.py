import bpy,json,math,hashlib
from pathlib import Path
R=Path.cwd();src=bpy.data.materials['Separate organic eyes'];m=src.copy();m.name='V246 native iris radial microstructure'
N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];src_col=p.inputs['Base Color'].links[0].from_socket
uv=N.new('ShaderNodeUVMap');uv.uv_map='NativeUV';uv.name='V246 original licensed atlas UV'
sep=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs[0],sep.inputs[0])
cmp=N.new('ShaderNodeMath');cmp.operation='GREATER_THAN';cmp.inputs[1].default_value=.5;L.new(sep.outputs['X'],cmp.inputs[0])
center=N.new('ShaderNodeMixRGB');center.blend_type='MIX';center.inputs[1].default_value=(.2890625,.2890625,0,1);center.inputs[2].default_value=(.70703125,.7021484375,0,1);L.new(cmp.outputs[0],center.inputs[0])
d=N.new('ShaderNodeVectorMath');d.operation='SUBTRACT';d.name='V246 native iris centered UV direction';L.new(uv.outputs[0],d.inputs[0]);L.new(center.outputs[0],d.inputs[1])
norm=N.new('ShaderNodeVectorMath');norm.operation='NORMALIZE';L.new(d.outputs['Vector'],norm.inputs[0])
length=N.new('ShaderNodeVectorMath');length.operation='LENGTH';L.new(d.outputs['Vector'],length.inputs[0])
ang=N.new('ShaderNodeSeparateXYZ');L.new(norm.outputs['Vector'],ang.inputs[0])
# Long radial fibers: noise varies rapidly with angular direction but more slowly across radius.
r=N.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=5.;L.new(length.outputs['Value'],r.inputs[0])
vec=N.new('ShaderNodeCombineXYZ');L.new(ang.outputs['X'],vec.inputs['X']);L.new(ang.outputs['Y'],vec.inputs['Y']);L.new(r.outputs[0],vec.inputs['Z'])
noise=N.new('ShaderNodeTexNoise');noise.name='V246 procedural radial iris striation';noise.inputs['Scale'].default_value=34;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.58;L.new(vec.outputs[0],noise.inputs['Vector'])
am=N.new('ShaderNodeMapRange');am.interpolation_type='SMOOTHERSTEP';am.inputs['From Min'].default_value=.039;am.inputs['From Max'].default_value=.053;am.inputs['To Min'].default_value=0.;am.inputs['To Max'].default_value=1.;L.new(length.outputs['Value'],am.inputs['Value'])
bm=N.new('ShaderNodeMapRange');bm.interpolation_type='SMOOTHERSTEP';bm.inputs['From Min'].default_value=.103;bm.inputs['From Max'].default_value=.119;bm.inputs['To Min'].default_value=1.;bm.inputs['To Max'].default_value=0.;L.new(length.outputs['Value'],bm.inputs['Value'])
mask=N.new('ShaderNodeMath');mask.operation='MULTIPLY';mask.name='V246 protector pupil and sclera';L.new(am.outputs['Result'],mask.inputs[0]);L.new(bm.outputs['Result'],mask.inputs[1])
strength=N.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.55;L.new(mask.outputs[0],strength.inputs[0])
ramp=N.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.78;ramp.inputs['To Max'].default_value=1.13;L.new(noise.outputs['Fac'],ramp.inputs['Value'])
mul=N.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.name='V246 original licensed iris pigmentation retained';L.new(strength.outputs[0],mul.inputs[0]);L.new(src_col,mul.inputs[1]);L.new(ramp.outputs['Result'],mul.inputs[2])
for lk in list(p.inputs['Base Color'].links):L.remove(lk)
L.new(mul.outputs[0],p.inputs['Base Color'])
b=N.new('ShaderNodeBump');b.name='V246 subtle physical iris radial relief';b.inputs['Distance'].default_value=.000040
s=N.new('ShaderNodeMath');s.operation='MULTIPLY';s.inputs[1].default_value=.18;L.new(mask.outputs[0],s.inputs[0]);L.new(s.outputs[0],b.inputs['Strength']);L.new(noise.outputs['Fac'],b.inputs['Height'])
for lk in list(p.inputs['Normal'].links):L.new(lk.from_socket,b.inputs['Normal']);L.remove(lk)
L.new(b.outputs['Normal'],p.inputs['Normal'])
objs=[bpy.data.objects['V244 native isolated '+q+' inner globe']for q in ['L','R']]
for o in objs:o.data.materials[0]=m
info={'parent':'V245','actual_inner_eye_objects':[o.name for o in objs],'new_actual_shader':m.name,'actual_native_iris_uv_centers':[[.2890625,.2890625],[.70703125,.7021484375]],'actual_annular_uv_mask':[.039,.053,.103,.119],'color_modulation_multiplier_range':[.78,1.13],'max_blend':.55,'actual_bump_strength_max':.18,'actual_bump_distance_m':.00004,'pupil_sclera_and_original_image_preserved':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'geometry_unchanged':True,'not_measured_anatomical_calibration':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v246.blend'),compress=True);(R/'iris-fiber-study-v246.json').write_text(json.dumps(info,indent=2));print(info)
