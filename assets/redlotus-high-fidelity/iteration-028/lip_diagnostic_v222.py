import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v221.blend'))
m=bpy.data.materials['CC0 skin – native UV'];n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];old=p.inputs['Base Color'].links[0].from_socket
assert n['Color Attribute'].layer_name=='MakeupMasksV11';mask=n['Separate Color'].outputs['Green']
r=n.new('ShaderNodeMapRange');r.name=r.label='V222 diagnostic lip mask isolation';r.clamp=True;r.inputs['From Min'].default_value=.05;r.inputs['From Max'].default_value=.45;l.new(mask,r.inputs['Value'])
blend=n.new('ShaderNodeMixRGB');blend.name=blend.label='V222 diagnostic temporarily replace lip-color component';blend.inputs[2].default_value=(.48,.18,.16,1);l.new(r.outputs['Result'],blend.inputs['Fac']);l.new(old,blend.inputs[1]);l.new(blend.outputs['Color'],p.inputs['Base Color'])
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v222.blend'),compress=True);(R/'lip-diagnostic-v222.json').write_text(json.dumps({'parent':'V221','diagnostic_only':True,'purpose':'isolate dark seam from actual geometry versus original skin atlas color','green_lip_mask':True,'no_mesh_or_joint_edits':True},indent=2))
