import bpy,json,hashlib
from pathlib import Path
from collections import defaultdict
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v213.blend'))
eye=bpy.data.objects['Separate organic eyes'];mesh=eye.data;old=bpy.data.materials['Separate organic eyes']
g=json.loads((R/'eye-geometry-v213.json').read_text());outer=set()
for comp in g['components']:
 if comp['vertices']==256:outer.update(comp['component_indices'])
assert len(outer)==512 and len(mesh.vertices)==1064
geometry_before=[tuple(v.co) for v in mesh.vertices]
mat=bpy.data.materials.new('V214 optical cornea • existing outer shell');mat.use_nodes=True
n=mat.node_tree.nodes; n.clear();p=n.new('ShaderNodeBsdfPrincipled');out=n.new('ShaderNodeOutputMaterial')
p.inputs['Base Color'].default_value=(.98,.99,1,1)
p.inputs['Transmission Weight'].default_value=1
p.inputs['IOR'].default_value=1.376
p.inputs['Roughness'].default_value=.055
p.inputs['Specular IOR Level'].default_value=.5
mat.node_tree.links.new(p.outputs['BSDF'],out.inputs['Surface'])
mesh.materials.append(mat);slot=len(mesh.materials)-1
count=0
for f in mesh.polygons:
 flags=[i in outer for i in f.vertices]
 assert all(flags) or not any(flags)
 if all(flags):f.material_index=slot;count+=1
assert count==490
inner=next(n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
sp=inner.inputs['Specular IOR Level'];before=sp.default_value
assert not sp.is_linked
sp.default_value=.12
assert geometry_before==[tuple(v.co) for v in mesh.vertices]
body=bpy.data.objects['Continuous organic body and flexible suit']
keys=[k.name for k in body.data.shape_keys.key_blocks]
assert len(keys)==35,len(keys)
textures={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images}
assert len(textures)==5
study={'parent':'V213','actual_outer_shell_vertices':len(outer),'actual_outer_shell_faces':count,'actual_inner_remaining_faces':len(mesh.polygons)-count,'transmission':1,'ior':1.376,'roughness':.055,'inner_specular_before':before,'inner_specular_after':.12,'geometry_unchanged':True,'native_face_keys':keys,'packed_texture_sha256':textures,'not_visual_acceptance':True}
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v214.blend'),compress=True)
(R/'cornea-study-v214.json').write_text(json.dumps(study,indent=2))
print(json.dumps(study))
