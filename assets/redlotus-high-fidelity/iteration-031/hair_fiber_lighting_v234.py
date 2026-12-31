import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
mapped={};stats=[];objects=[]
for o in hair.all_objects:
 if o.type!='CURVE' or o.hide_render:continue
 for i,m in enumerate(list(o.data.materials)):
  if not m or not m.use_nodes:continue
  if m.name not in mapped:
   source=m;nm=m.copy();nm.name='V234 physical keratin blend '+str(len(mapped)).zfill(2)
   nt=nm.node_tree;n=nt.nodes;links=nt.links;old=next(x for x in n if x.type=='BSDF_PRINCIPLED');out=next(x for x in n if x.type=='OUTPUT_MATERIAL')
   color=tuple(old.inputs['Base Color'].default_value);r=float(old.inputs['Roughness'].default_value)
   # Native Cycles dedicated hair scattering component as an explicit blend
   # with original surface shader: tube and legacy spline geometry remain actual 3D.
   ker=n.new('ShaderNodeBsdfHairPrincipled');ker.name='V234 longitudinal keratin scattering';ker.parametrization='COLOR'
   ker.inputs['Color'].default_value=(max(.015,min(.28,color[0]*1.18)),max(.006,min(.18,color[1]*1.10)),max(.008,min(.20,color[2]*1.12)),1)
   ker.inputs['Roughness'].default_value=max(.25,min(.40,r*.83));ker.inputs['Radial Roughness'].default_value=.33;ker.inputs['Coat'].default_value=.025
   ker.inputs['IOR'].default_value=1.55;ker.inputs['Offset'].default_value=.034906585
   mix=n.new('ShaderNodeMixShader');mix.name='V234 measured comparison 0.65 keratin scattering';mix.inputs[0].default_value=.65
   for lk in list(out.inputs['Surface'].links):links.remove(lk)
   links.new(old.outputs['BSDF'],mix.inputs[1]);links.new(ker.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs['Surface'])
   mapped[m.name]=nm
   stats.append(dict(original=m.name,replacement=nm.name,original_base_color=color,keratin_direct_color=list(ker.inputs['Color'].default_value),roughness=ker.inputs['Roughness'].default_value,radial_roughness=.33,blend=.65))
  o.data.materials[i]=mapped[m.name]
 objects.append(o.name)
assert len(objects)>40 and len(mapped)>5
info={'parent':'V233','actual_changed_hair_curve_objects':len(objects),'actual_distinct_materials':len(mapped),'actual_new_materials':stats,'physical_fiber_scattering_test_not_reference_projection':True,'core_mesh_face_body_hardware_unchanged':True,'original_packed_texture_hashes':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v234.blend'),compress=True)
(R/'hair-fiber-scattering-study-v234.json').write_text(json.dumps(info,indent=2))
print('ACTUAL',len(objects),len(mapped))
