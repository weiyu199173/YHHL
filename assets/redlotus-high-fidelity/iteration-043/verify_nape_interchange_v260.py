"""Actual evaluated skin clearance and independent V260 cuff/hem GLB roundtrip."""
import bpy,json,hashlib,struct,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v260.blend'));dg=bpy.context.evaluated_depsgraph_get()
r=json.loads((R/'nape-cuff-fit-study-v260.json').read_text());body=bpy.data.objects[r['actual_source_body']]
ev=body.evaluated_get(dg);bm=ev.to_mesh();vs=[body.matrix_world@v.co for v in bm.vertices];bvh=BVHTree.FromPolygons(vs,[tuple(p.vertices)for p in bm.polygons])
created=[];reports=[]
def bbox(ob):
 return [[min((ob.matrix_world@v.co)[i]for v in ob.data.vertices)for i in range(3)],[max((ob.matrix_world@v.co)[i]for v in ob.data.vertices)for i in range(3)]]
for name in [r['actual_panel_object'],r['actual_hem_object']]:
 o=bpy.data.objects[name];e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);q=bpy.data.objects.new(o.name+' • interchange',me);bpy.context.scene.collection.objects.link(q);q.matrix_world=o.matrix_world.copy();created.append(q)
 ds=[];signed=[]
 for v in me.vertices:
  p=q.matrix_world@v.co;loc,normal,idx,dist=bvh.find_nearest(p)
  ds.append(dist*1000);signed.append((p-loc).dot(normal)*1000)
 rep={'source':name,'evaluated_vertices':len(me.vertices),'evaluated_polygons':len(me.polygons),'unsigned_nearest_skin_gap_mm':[float(np.min(ds)),float(np.median(ds)),float(np.max(ds))],'signed_nearest_surface_mm':[float(np.min(signed)),float(np.median(signed)),float(np.max(signed))],'negative_signed_vertices':sum(x<-.01 for x in signed),'bbox':bbox(q)};reports.append(rep)
ev.to_mesh_clear()
bpy.ops.object.select_all(action='DESELECT')
for o in created:o.select_set(True)
bpy.context.view_layer.objects.active=created[0]
out=R/'nape-cuff-interchange-v260.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==2
bpy.ops.import_scene.gltf(filepath=str(out));im=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert len(im)==2
pairs=[]
for z in reports:
 o=min(im,key=lambda x:sum(abs(a-b)for v,w in zip(z['bbox'],bbox(x))for a,b in zip(v,w)));im.remove(o);err=max(abs(a-b)for v,w in zip(z['bbox'],bbox(o))for a,b in zip(v,w));assert err<1e-5
 pairs.append({'original':z['source'],'imported':o.name,'bbox_max_error_m':err})
result={'actual_master':'V260','actual_exported_independent_meshes':2,'actual_reimported_independent_meshes':2,'actual_original_evaluated_parts':reports,'pairs':pairs,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'clearance_note':'nearest evaluated skin surface signed-normal diagnostic in this neutral pose; not a full rig collision test','scope':'two independently editable new pieces, full native geometry in master'}
(R/'nape-cuff-interchange-study-v260.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
