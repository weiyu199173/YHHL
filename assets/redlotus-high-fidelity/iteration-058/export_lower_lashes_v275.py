"""Actual evaluated sweep mesh interchange: two independent lower lash groups only."""
import bpy,json,hashlib,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v275.blend'));s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
bpy.ops.object.select_all(action='DESELECT');records=[];obs=[]
for side in ('L','R'):
 o=bpy.data.objects[f'V275 {side} actual aperture-rooted lower fibers'];ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);me.name=f'V275 baked native {side} lower fiber sweeps'
 ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);ob.matrix_world=o.matrix_world.copy();ob.select_set(True);obs.append(ob)
 me.calc_loop_triangles();records.append({'object':ob.name,'native_spline_count':len(o.data.splines),'actual_evaluated_vertices':len(me.vertices),'evaluated_faces':len(me.polygons),'triangles':len(me.loop_triangles),'native_material_slots':[x.name for x in me.materials]})
bpy.context.view_layer.objects.active=obs[0];out=R/'lower-lash-interchange-v275.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==2
bpy.ops.import_scene.gltf(filepath=str(out));im=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(im)==2,im
reimport=[]
for o in im:o.data.calc_loop_triangles();reimport.append({'name':o.name,'vertices':len(o.data.vertices),'triangles':len(o.data.loop_triangles),'material_slots':[x.name for x in o.data.materials]})
assert sorted(x['triangles']for x in reimport)==sorted(x['triangles']for x in records)
res={'source':'V275','actual_source_curve_groups':records,'actual_GLTF_mesh_count':len(j['meshes']),'reimported':reimport,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'two actual evaluated lower fiber sweep groups, not full body rig, PBR hair texture, or dynamic eyelid binding'}
(R/'lower-lash-interchange-study-v275.json').write_text(json.dumps(res,indent=2));print(res)
