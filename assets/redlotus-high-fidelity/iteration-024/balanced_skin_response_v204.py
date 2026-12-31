import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v203.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];m=next(m for m in body.data.materials if m.name=='CC0 skin – native UV');nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
# V203 actual front portrait still exposes a very harsh specular band near lateral cheek.
# Hand-art-directed physical skin optical response (not raster retouch).
# Preserve the new V200 native facial pigment chain, all five licensed images and geometry.
keys=['Specular IOR Level','Coat Weight','Coat Roughness','Subsurface Weight','Subsurface Scale','Subsurface Radius']
def read(k):
 v=b.inputs[k].default_value
 try:return list(v)
 except TypeError:return float(v)
before={k:read(k) for k in keys}
b.inputs['Specular IOR Level'].default_value=.34;b.inputs['Coat Weight'].default_value=.012;b.inputs['Coat Roughness'].default_value=.41
b.inputs['Subsurface Weight'].default_value=.21;b.inputs['Subsurface Scale'].default_value=.0045
b.inputs['Subsurface Radius'].default_value=(1,.43,.25)
old=b.inputs['Roughness'].links[0].from_socket;mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=1.09;nt.links.new(old,mul.inputs[0]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v204-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v204.blend'),compress=True)
(R/'balanced-skin-response-study-v204.json').write_text(json.dumps({'actual_before':before,'actual_after':{k:read(k) for k in keys},'actual_roughness_multiplier':1.09,'original_face_geometry_native_uv_color_mask_normals_preserved':True,'draft_not_accepted':True},indent=2))
