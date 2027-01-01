"""Native affected crown mesh interchange; actual old per-lock morph controls
remain on Blender master and any shape-bearing mesh in the GLB."""
import bpy,json,hashlib,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v261.blend'))
r=json.loads((R/'side-ridge-relief-study-v261.json').read_text())
meshes=[bpy.data.objects[x['object']]for x in r['actual_changed_objects']if x['type']=='MESH']
assert len(meshes)==r['native_meshes_changed']
bpy.ops.object.select_all(action='DESELECT')
before=[]
for o in meshes:
 o.select_set(True)
 before.append({'name':o.name,'mesh_data':o.data.name,'vertices':len(o.data.vertices),'polygons':len(o.data.polygons),'morph_keys':[k.name for k in o.data.shape_keys.key_blocks[1:]]if o.data.shape_keys else []})
bpy.context.view_layer.objects.active=meshes[0]
out=R/'side-ridge-interchange-v261.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==len(meshes)
nkeys=sum(len(q['morph_keys'])for q in before)
assert sum(len(m.get('extras',{}).get('targetNames',[]))for m in j['meshes'])==nkeys
bpy.ops.import_scene.gltf(filepath=str(out));im=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(im)==len(meshes)
imported_keys=sum(len(o.data.shape_keys.key_blocks)-1 for o in im if o.data.shape_keys);assert imported_keys==nkeys
rr={'actual_master':'V261','actual_exported_independent_crown_meshes':len(meshes),'actual_reimported_independent_crown_meshes':len(im),'actual_preserved_mesh_morph_keys':nkeys,'actual_reimported_mesh_morph_keys':imported_keys,'actual_original_meshes':before,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'affected V52 side ridge native meshes only, full editable curves retained in packed master, not final runtime LOD'}
(R/'side-ridge-interchange-study-v261.json').write_text(json.dumps(rr,indent=2));print(json.dumps(rr,indent=2))
