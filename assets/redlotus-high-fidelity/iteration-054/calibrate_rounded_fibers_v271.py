"""V271 B: actual visible groom now much more prominent than ribbon support.
Retain all 900 original strands/geometry/radii/colors, calibrate only five
copied shared keratin shaders to avoid over-bright uniform band."""
import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'draft-master-v271a.blend'))
mats={};changes={}
for i in range(23,28):
 old=bpy.data.materials[f'V234 physical keratin blend {i}'];old.use_fake_user=True
 m=old.copy();m.name=f'V271 isolated rounded crest keratin {i}'
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');h=next(n for n in m.node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED');mix=next(n for n in m.node_tree.nodes if n.type=='MIX_SHADER')
 res={}
 for node,label,params in [(n,'surface',{'Specular IOR Level':.16,'Roughness':.52,'Anisotropic':.58}),(h,'keratin',{'Roughness':.47,'Radial Roughness':.48,'Coat':0.,'Reflection':.45,'Secondary Reflection':.52,'Transmission':.8})]:
  for k,v in params.items():
   inp=node.inputs.get(k)
   if inp is not None:res[label+' '+k]=[float(inp.default_value),v];inp.default_value=v
 res['blend']=[float(mix.inputs[0].default_value),.28];mix.inputs[0].default_value=.28
 changes[m.name]={'source':old.name,'changes':res,'native_pigment_unchanged':True}
 mats[old.name]=m
objs=[]
for j in range(6):
 o=bpy.data.objects[f'V67 individual front outer crest fiber family {j}'];oldnames=[m.name for m in o.data.materials]
 assert all(n in mats for n in oldnames)
 for i,n in enumerate(oldnames):o.data.materials[i]=mats[n]
 objs.append(o.name)
out={'actual_affected_original_fiber_groups':objs,'actual_fiber_paths':900,'source_materials_retained':list(mats),'isolated_shader_changes':changes,'no_geometry_or_light_changes':True}
(R/'rounded-fiber-material-study-v271.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v271.blend'),compress=True)
