import bpy,json,struct,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v219.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];me=body.data;keys=me.shape_keys.key_blocks
# A separate actual head-only interoperability proof; not a baked final runtime LOD.
# Keep exact subset of original polygons/native UV and all editable native morph deltas.
# Avoid unsupported full character procedures for this proof export; use the same CC0 atlas.
sel=[p for p in me.polygons if all((body.matrix_world@me.vertices[i].co).z>.034 for i in p.vertices)]
ids=sorted({i for p in sel for i in p.vertices});remap={i:j for j,i in enumerate(ids)}
new=bpy.data.meshes.new('V219 native head morph interchange mesh');new.from_pydata([keys[0].data[i].co for i in ids],[],[tuple(remap[i] for i in p.vertices) for p in sel]);new.update()
ob=bpy.data.objects.new('V219 editable CC0 native head test',new);s.collection.objects.link(ob);ob.matrix_world=body.matrix_world.copy()
uv=new.uv_layers.new(name='NativeUV')
for p,q in zip(new.polygons,sel):
 for dst,src in zip(p.loop_indices,q.loop_indices):uv.data[dst].uv=me.uv_layers['NativeUV'].data[src].uv
 p.use_smooth=True
mat=bpy.data.materials.new('V219 interoperability CC0 native skin atlas');mat.use_nodes=True;nt=mat.node_tree;b=nt.nodes.get('Principled BSDF')
im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images['young_lightskinned_female_diffuse3.png'];nt.links.new(im.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;new.materials.append(mat)
ob.shape_key_add(name='Basis',from_mix=False)
for k in keys[1:]:
 q=ob.shape_key_add(name=k.name,from_mix=False)
 for j,i in enumerate(ids):q.data[j].co=k.data[i].co
 q.value=k.value
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
out=R/'native-head-interchange-v219.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_materials='EXPORT')
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
m=j['meshes'][0];names=m['extras']['targetNames'];prims=m['primitives'];assert len(names)==len(keys)-1 and all(len(p['targets'])==len(names) for p in prims)
# Actual independent import and shape-key reconstruction from the produced GLB.
bpy.ops.import_scene.gltf(filepath=str(out));imported=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert len(imported)==1
imob=imported[0];k2=imob.data.shape_keys.key_blocks;assert len(k2)==len(keys) and [k.name for k in k2][1:]==names
(R/'native-head-interchange-study-v219.json').write_text(json.dumps({'actual_source_master':'V219','actual_subset_vertices':len(ids),'actual_subset_polygons':len(sel),'actual_exported_morph_targets':len(names),'actual_reimported_morph_targets':len(k2)-1,'actual_glb_primitive_count':len(prims),'actual_morph_names':names,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'original_cc0_native_atlas_only':True,'geometry_only_interchange_proof_not_final_runtime_asset':True,'draft_not_accepted':True},indent=2))
