"""Real evaluated mesh interchange for six independently editable added curve bundles."""
import bpy,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v258.blend'))
source=json.loads((R/'surface-groom-study-v258.json').read_text());dg=bpy.context.evaluated_depsgraph_get()
created=[];before=[]
for q in source['sources']:
 o=bpy.data.objects[q['new_curve_object']];assert o.type=='CURVE' and len(o.data.splines)==q['independent_splines']
 ev=o.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
 ob=bpy.data.objects.new(o.name+' • interchange mesh',mesh);bpy.context.scene.collection.objects.link(ob);ob.matrix_world=o.matrix_world.copy();created.append(ob)
 def bbox(ob):return [[min((ob.matrix_world@v.co)[i]for v in ob.data.vertices)for i in range(3)],[max((ob.matrix_world@v.co)[i]for v in ob.data.vertices)for i in range(3)]]
 before.append({'name':ob.name,'vertices':len(mesh.vertices),'polygons':len(mesh.polygons),'bbox':bbox(ob)})
bpy.ops.object.select_all(action='DESELECT')
for o in created:o.select_set(True)
bpy.context.view_layer.objects.active=created[0]
out=R/'crown-microbundle-interchange-v258.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==len(created)
bpy.ops.import_scene.gltf(filepath=str(out));im=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(im)==len(created)
# Imported names can receive .001 suffix, match by closest bounding boxes.
pairs=[];unused=im[:]
for q in before:
 x=min(unused,key=lambda o:sum(abs(a-b)for u,v in zip(q['bbox'],bbox(o))for a,b in zip(u,v)));unused.remove(x);err=max(abs(a-b)for u,v in zip(q['bbox'],bbox(x))for a,b in zip(u,v));assert err<1e-5
 pairs.append(dict(source=q['name'],imported=x.name,source_vertices=q['vertices'],source_polygons=q['polygons'],imported_vertices=len(x.data.vertices),imported_polygons=len(x.data.polygons),bbox_max_error_m=err))
r={'actual_master':'V258','actual_exported_meshes':len(created),'actual_reimported_meshes':len(im),'actual_curve_splines':source['actual_independent_splines'],'actual_original_meshes':before,'pairs':pairs,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'evaluated microbundle mesh proxy; original Blender curves remain editable; not final hair runtime LOD'}
(R/'crown-microbundle-interchange-study-v258.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
