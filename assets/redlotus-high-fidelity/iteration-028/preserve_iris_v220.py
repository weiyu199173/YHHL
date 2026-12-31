import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v219.blend'))
m=bpy.data.materials['Separate organic eyes'];n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
im=next(x for x in n if x.type=='TEX_IMAGE' and x.image and x.image.name=='brown_eye.png')
old=p.inputs['Base Color'].links[0].from_node.name
h=n.new('ShaderNodeHueSaturation');h.name=h.label='V220 preserve original native radial iris and sclera color';h.inputs['Saturation'].default_value=.80;h.inputs['Value'].default_value=.96;h.inputs['Fac'].default_value=1.0;l.new(im.outputs['Color'],h.inputs['Color']);l.new(h.outputs['Color'],p.inputs['Base Color'])
eye=bpy.data.objects['Separate organic eyes'];body=bpy.data.objects['Continuous organic body and flexible suit'];assert len(eye.data.vertices)==1064 and len(body.data.shape_keys.key_blocks)==35 and len(bpy.data.images)==5
info={'parent':'V219','only_material_change':'base color source switched from historical layered channel mix to direct original CC0 eye radial atlas with saturation .8/value .96','previous_base_color_node':old,'unchanged_geometry':True,'preserved_packed_images':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v220.blend'),compress=True);(R/'iris-study-v220.json').write_text(json.dumps(info,indent=2))
