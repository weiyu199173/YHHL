import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v217.blend'))
m=bpy.data.materials['Separate organic eyes'];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
s=p.inputs['Coat Weight'];assert not s.is_linked and abs(s.default_value-.3)<.001
before=s.default_value;s.default_value=.025
# Change exactly one property: identify coat contribution relative to V217.
info={'parent':'V217','reason':'V218 zero-reflection isolation removed large iris highlights, original inner shader Coat Weight still .30','only_modified_property':'inner eye Coat Weight','before':before,'after':s.default_value,'preserved_5_packed_images':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'not_visually_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v219.blend'),compress=True);(R/'coat-study-v219.json').write_text(json.dumps(info,indent=2))
