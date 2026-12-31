import bpy,json,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v95.blend'))
s=bpy.context.scene;manifest={}
for name,labels in [('earcup-silver-crescents-v95',('V90 actual fitted side silver crescent surface','V90 side upper red inset','V90 side lower small red inset')),('shoulder-rims-v95',('V94 truly face-visible crescent ',))]:
 bpy.ops.object.select_all(action='DESELECT')
 selected=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(k in o.name for k in labels)]
 assert len(selected)>1,(name,[o.name for o in selected])
 for o in selected:o.select_set(True)
 bpy.context.view_layer.objects.active=selected[0]
 f=R/(name+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);assert len(g['meshes'])==len(selected) and not g.get('images')
 manifest[name]={'file_bytes':len(b),'selected_actual_mesh_names':[o.name for o in selected],'glb_meshes':len(g['meshes']),'glb_embedded_images':len(g.get('images',[]))}
# Load into new empty scene, explicitly verify separate mesh counts with Blender native glTF import.
for name in manifest:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(R/(name+'.glb')))
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 assert len(meshes)==manifest[name]['glb_meshes'];manifest[name]['actual_reimported_mesh_objects']=len(meshes)
 manifest[name]['actual_reimported_vertex_count']=sum(len(o.data.vertices) for o in meshes)
(R/'component-export-study-v95.json').write_text(json.dumps(manifest,indent=2))
