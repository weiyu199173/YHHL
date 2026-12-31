import bpy,sys,os,json,hashlib,struct
from pathlib import Path
R=Path.cwd();v=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
cores=[o for o in hair.all_objects if o.type=='MESH' and not o.hide_render and o.data.shape_keys and 'V233 feathered distal taper' in o.data.shape_keys.key_blocks]
assert len(cores)==11,len(cores)
bpy.ops.object.select_all(action='DESELECT')
for o in cores:o.select_set(True)
bpy.context.view_layer.objects.active=cores[0]
original=[{'name':o.name,'mesh_vertices':len(o.data.vertices),'shape_keys':[k.name for k in o.data.shape_keys.key_blocks[1:]]} for o in cores]
out=R/f'forelock-core-interchange-v{v}.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_materials='EXPORT')
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==11
assert all(m['extras']['targetNames']==['V233 feathered distal taper'] and all(len(p['targets'])==1 for p in m['primitives']) for m in j['meshes'])
bpy.ops.import_scene.gltf(filepath=str(out));imported=[x for x in bpy.context.selected_objects if x.type=='MESH']
assert len(imported)==11 and all(o.data.shape_keys and 'V233 feathered distal taper' in o.data.shape_keys.key_blocks for o in imported)
info={'actual_master':v,'actual_exported_independent_core_objects':len(cores),'original':original,'actual_reimported_core_objects':len(imported),'actual_total_original_vertices':sum(x['mesh_vertices'] for x in original),'actual_reimported_morph_keys':sum(len(o.data.shape_keys.key_blocks)-1 for o in imported),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'11 compact supported hair meshes only; fine curve strands remain editable in Blender; not final runtime hair LOD'}
(R/f'forelock-interchange-study-v{v}.json').write_text(json.dumps(info,indent=2));print(info)
