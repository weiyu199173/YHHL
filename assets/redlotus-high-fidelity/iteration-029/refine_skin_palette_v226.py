import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v225.blend'))
m=bpy.data.materials['CC0 skin – native UV'];n=m.node_tree.nodes;p=n['Principled BSDF']
# Direction from private design: restrained cheek flush, less pink/porcelain skin,
# deeper muted wine lips, preserving native texture and physically rendered lighting.
changes=[]
def color(name,new):
 sock=n[name].inputs['Color2'];before=list(sock.default_value);sock.default_value=new;changes.append({'node':name,'socket':'Color2','before':before,'after':list(sock.default_value)})
color('Mix (Legacy)',(.665,.625,.590,1))
color('Mix (Legacy).001',(.165,.055,.060,1))
color('Mix (Legacy).002',(.151,.039,.045,1))
color('Mix (Legacy).007',(.325,.115,.116,1))
a=n['Math.003'];assert a.operation=='MULTIPLY' and a.inputs[0].is_linked and not a.inputs[1].is_linked
old=float(a.inputs[1].default_value);a.inputs[1].default_value=old*.62;changes.append({'node':a.name,'socket':'unlinked multiplier of original cheek-mask','before':old,'after':float(a.inputs[1].default_value)})
body=bpy.data.objects['Continuous organic body and flexible suit'];assert len(body.data.shape_keys.key_blocks)==39
images={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images};prior=json.loads((R/'master-v224-audit.json').read_text())['images'];assert images=={k:v['sha256'] for k,v in prior.items()}
data={'parent':'V225','actual_material':'CC0 skin – native UV','changes':changes,'five_original_packed_texture_hashes':images,'geometry_38_shape_keys_unchanged':True,'physical_lighting_unchanged_for_macro_render':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v226.blend'),compress=True)
(R/'skin-palette-study-v226.json').write_text(json.dumps(data,indent=2));print(data)
