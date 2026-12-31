import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v220.blend'))
m=bpy.data.materials['Separate organic eyes'];n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
old=n['Mix (Legacy).003'];raw=n['V220 preserve original native radial iris and sclera color'];blend=n.new('ShaderNodeMixRGB');blend.name=blend.label='V221 preserve subtle native radial variation while moderating red tint';blend.blend_type='MIX';blend.inputs[0].default_value=.42;l.new(old.outputs['Color'],blend.inputs[1]);l.new(raw.outputs['Color'],blend.inputs[2]);l.new(blend.outputs['Color'],p.inputs['Base Color'])
info={'parent':'V220','single_change':'blend V219 processed eye color with 42% direct original atlas color','actual_mix':.42,'reason':'V220 retains native radial detail but visibly too red; restore natural brown balance without returning to flat iris','packed_images_sha256':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'geometry_unchanged':True,'not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v221.blend'),compress=True);(R/'iris-study-v221.json').write_text(json.dumps(info,indent=2))
