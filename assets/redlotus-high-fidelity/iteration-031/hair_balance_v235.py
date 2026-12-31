import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();h=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];mats={m.name:m for o in h.all_objects if o.type=='CURVE' and not o.hide_render for m in o.data.materials if m and m.name.startswith('V234 physical keratin blend')}
assert len(mats)==60
for m in mats.values():
 node=m.node_tree.nodes.get('V234 measured comparison 0.65 keratin scattering');assert node
 node.inputs[0].default_value=.36;node.name='V235 balanced dark auburn 0.36 keratin scattering'
data={'parent':'V234','actual_hair_curve_materials_changed':len(mats),'prior_keratin_blend':.65,'new_keratin_blend':.36,'actual_changed_curve_objects':sum(o.type=='CURVE' and not o.hide_render for o in h.all_objects),'geometry_unchanged':True,'original_texture_hashes':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v235.blend'),compress=True);(R/'hair-balance-study-v235.json').write_text(json.dumps(data,indent=2));print(data)
