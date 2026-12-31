import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v182.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];m=next(m for m in body.data.materials if m and m.name=='CC0 skin – native UV');nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
# V181 actual portrait showed slightly waxy, flat skin response. The actual existing SSS spatial
# scale was 50mm on a metre-scaled character, broad for a skin surface. Reduce the scattering
# distance while preserving the licensed texture, makeup mask, and all genuine color/normals.
keys=['Subsurface Weight','Subsurface Radius','Subsurface Scale','Specular IOR Level','Coat Weight','Coat Roughness']
def read(k):
 v=b.inputs[k].default_value
 try:return list(v)
 except:return float(v)
before={k:read(k) for k in keys}
b.inputs['Subsurface Weight'].default_value=.17
b.inputs['Subsurface Radius'].default_value=(1,.40,.23)
b.inputs['Subsurface Scale'].default_value=.006
b.inputs['Specular IOR Level'].default_value=.42
b.inputs['Coat Weight'].default_value=.025;b.inputs['Coat Roughness'].default_value=.32
old=b.inputs['Roughness'].links[0].from_socket;mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.96;nt.links.new(old,mul.inputs[0]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
after={k:read(k) for k in keys};assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v183-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v183.blend'),compress=True);(R/'skin-optical-scale-study-v183.json').write_text(json.dumps({'actual_before':before,'actual_after':after,'actual_original_roughness_chain_preserved_multiplier':.96,'actual_original_cc0_native_uv_and_makeup_and_normals_unchanged':True,'actual_skin_geometry_unchanged':True,'draft_not_accepted':True},indent=2))
