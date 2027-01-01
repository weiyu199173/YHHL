"""V270 C: preserve corrected geometry and native groom UV; reduce excessive
cross-row hard sheen of six actual support ribbons only, with original
procedural directional maps and tangent. Old material recoverable."""
import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'draft-master-v270b.blend'))
old=bpy.data.materials['V264 groom aligned | V67 natural swept warm auburn ridge volume'];old.use_fake_user=True
m=old.copy();m.name='V270 restrained auburn directional ribbon support';m.use_fake_user=True
n=m.node_tree.nodes['Principled BSDF'];normal=m.node_tree.nodes['Normal Map']
changes={}
for key,val in [('Roughness',.57),('Specular IOR Level',.15),('Anisotropic',.65)]:
 changes[key]=[float(n.inputs[key].default_value),val];n.inputs[key].default_value=val
changes['normal_strength']=[float(normal.inputs['Strength'].default_value),.32];normal.inputs['Strength'].default_value=.32
# Preserve actual all old textures and direction connections; no new image.
objects=[]
for i in range(6):
 o=bpy.data.objects[f'V67 actual outer crest glossy flowing ridge {i}'];assert o.data.materials[0]==old
 o.data.materials[0]=m;objects.append(o.name)
out={'actual_affected_ribbon_objects':objects,'old_native_material_retained':old.name,'new_native_material':m.name,'changes':changes,'original_directional_UV_tangent_and_texture_links_unchanged':True,'scope':'native physically motivated subdued support material, not repaint or light adjustment'}
(R/'v67-material-study-v270.json').write_text(json.dumps(out,indent=2));print(out)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v270.blend'),compress=True)
