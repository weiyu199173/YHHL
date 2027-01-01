import bpy,json,hashlib,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v264.blend'))
s=json.load(open('directional-surface-study-v264.json'));objects=[bpy.data.objects[x['object']]for x in s['actual_target_meshes']];assert len(objects)==34
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
# Native n-gons are kept in the authoring master. Export-only temporary
# triangulation permits Blender's glTF tangent calculation.
import bmesh
triangulated=0;changed_meshes=0
for o in objects:
 m=o.data;bm=bmesh.new();bm.from_mesh(m);fs=[f for f in bm.faces if len(f.verts)>4]
 if fs:
  triangulated+=len(fs);changed_meshes+=1;bmesh.ops.triangulate(bm,faces=fs);bm.to_mesh(m);m.update()
 bm.free()
out=R/'directional-surface-interchange-v264.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT')
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==34
mat=j['materials'];assert all('baseColorTexture'in m.get('pbrMetallicRoughness',{}) and 'normalTexture'in m for m in mat)
prims=[p for m in j['meshes']for p in m['primitives']]
assert all({'TEXCOORD_0','TANGENT','NORMAL'}<=set(p['attributes'])for p in prims)
bpy.ops.import_scene.gltf(filepath=str(out));im=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(im)==34
assert all(len(o.data.uv_layers)>0 for o in im)
for o in im:
 for m in o.data.materials:
  assert m and m.node_tree and any(n.type=='TEX_IMAGE'for n in m.node_tree.nodes) and any(n.type=='NORMAL_MAP'for n in m.node_tree.nodes)
rr={'export_only_ngons_triangulated':triangulated,'export_only_meshes_with_triangulation':changed_meshes,'actual_exported_meshes':len(j['meshes']),'actual_reimported_meshes':len(im),'real_glb_uv_and_tangent_primitives':len(prims),'actual_glb_materials':len(mat),'actual_glb_embedded_images':len(j['images']),'material_base_color_normal_present':True,'extensions_used':j.get('extensionsUsed',[]),'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'native meshes, UV, PBR original albedo/normal maps, tangent attribute; separate existing curve fibers remain in Blender master'}
json.dump(rr,open('directional-surface-interchange-study-v264.json','w'),indent=2);print(rr)
