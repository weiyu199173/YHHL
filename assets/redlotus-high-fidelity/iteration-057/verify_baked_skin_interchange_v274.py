"""Actual native head skin-only UV and 49 morphs exported with the evaluated
baked color diagnostic; not full PBR normal/SSS or rig export."""
import bpy,json,struct,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];me=body.data;keys=me.shape_keys.key_blocks
sel=[p for p in me.polygons if p.material_index==1 and all((body.matrix_world@me.vertices[i].co).z>.035 for i in p.vertices)]
ids=sorted({i for p in sel for i in p.vertices});remap={i:j for j,i in enumerate(ids)}
new=bpy.data.meshes.new('V274 native head skin UV baked color proof');new.from_pydata([keys[0].data[i].co for i in ids],[],[tuple(remap[i] for i in p.vertices) for p in sel]);new.update()
ob=bpy.data.objects.new('V274 editable native head skin',new);s.collection.objects.link(ob);ob.matrix_world=body.matrix_world.copy()
uv=new.uv_layers.new(name='NativeUV')
for p,q in zip(new.polygons,sel):
 for dst,src in zip(p.loop_indices,q.loop_indices):uv.data[dst].uv=me.uv_layers['NativeUV'].data[src].uv
 p.use_smooth=True
mat=bpy.data.materials.new('V274 baked actual skin color diagnostic');mat.use_nodes=True;nt=mat.node_tree;b=nt.nodes.get('Principled BSDF')
path=R/'v274-skin-basecolor-uv-diagnostic.png';im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(path));im.image.pack();nt.links.new(im.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;
roughpath=R/'v274-skin-roughness-uv-diagnostic.png';rt=nt.nodes.new('ShaderNodeTexImage');rt.image=bpy.data.images.load(str(roughpath));rt.image.colorspace_settings.name='Non-Color';rt.image.pack();sep=nt.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';nt.links.new(rt.outputs['Color'],sep.inputs[0]);nt.links.new(sep.outputs['Green'],b.inputs['Roughness']);new.materials.append(mat)
ob.shape_key_add(name=keys[0].name,from_mix=False)
for k in keys[1:]:
 q=ob.shape_key_add(name=k.name,from_mix=False)
 for j,i in enumerate(ids):q.data[j].co=k.data[i].co
 q.value=k.value
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
out=R/'baked-skin-interchange-v274.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_materials='EXPORT',export_texcoords=True)
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
mesh=j['meshes'][0];names=mesh['extras']['targetNames'];prims=mesh['primitives'];assert len(names)==len(keys)-1==49 and all(len(p['targets'])==49 and 'TEXCOORD_0'in p['attributes'] for p in prims)
assert j['materials'][0]['pbrMetallicRoughness'].get('baseColorTexture') is not None and j['materials'][0]['pbrMetallicRoughness'].get('metallicRoughnessTexture') is not None and len(j['images'])>=2
bpy.ops.import_scene.gltf(filepath=str(out));objs=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert len(objs)==1
imob=objs[0];k2=imob.data.shape_keys.key_blocks;assert len(k2)==len(keys) and [k.name for k in k2][1:]==names and len(imob.data.uv_layers)>0;assert any(n.type=='TEX_IMAGE'for n in imob.data.materials[0].node_tree.nodes)
result={'actual_source_master':'V274','actual_skin_subset_native_vertices':len(ids),'actual_skin_subset_polygons':len(sel),'actual_exported_morph_targets':49,'actual_reimported_morph_targets':len(k2)-1,'actual_reimported_UV':True,'actual_GLTF_embedded_baked_images':len(j['images']),'actual_GLTF_baked_roughness_texture':True,'actual_roughness_bake_sha256':hashlib.sha256(roughpath.read_bytes()).hexdigest(),'actual_bake_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'actual baked albedo and roughness + native head skin-only morph interchange, not whole body, specular extension, SSS, normal, eyes or complete rig'}
json.dump(result,open('baked-skin-interchange-study-v274.json','w'),indent=2);print(result)
