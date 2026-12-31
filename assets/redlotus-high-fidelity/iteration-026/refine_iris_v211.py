import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v210.blend'))
m=bpy.data.materials['Separate organic eyes'];n=m.node_tree.nodes
assert n['Mix (Legacy).003'].label=='V198 restrained natural desaturated slate-teal iris only'
# Existing V198 mask is the true annular UV iris isolation. Keep pupil/sclera
# isolation and licensed original radial texture; replace cold teal grading with
# subtle warm umber color that preserves local brightness variations.
changes={}
for name,val in [('Math.004',1.22),('Math.006',.76),('Math.008',.48),('Math.005',.009),('Math.007',.004),('Math.009',.002),('Math.003',.78)]:
 sock=n[name].inputs[1] if n[name].inputs[0].is_linked else n[name].inputs[0]
 assert not sock.is_linked,(name,sock.name)
 changes[name]={'pre':sock.default_value,'post':val};sock.default_value=val
# Do not tint sclera/iris indiscriminately. Neutralize cold global multiplier.
sock=n['Mix (Legacy)'].inputs['Color2'];changes['base neutralization']={'pre':list(sock.default_value),'post':[.74,.74,.72,1]};sock.default_value=(.74,.74,.72,1)
n['Mix (Legacy).003'].label='V211 natural warm umber iris • original radial CC0 atlas retained'
# Modest roughness to retain corneal catchlight and avoid plastic-like specular.
s=n['Map Range.002'].inputs['To Max'];changes['iris roughness']={'pre':s.default_value,'post':.235};s.default_value=.235
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
info={'parent':'V210','actual_material':'Separate organic eyes','changes':changes,'preserved_uv_mask':True,'preserved_original_radial_atlas_and_five_textures':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'eye_geometry_and_all_28_face_keys_unchanged':True,'candidate_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v211.blend'),compress=True)
(R/'iris-refinement-study-v211.json').write_text(json.dumps(info,indent=2))
