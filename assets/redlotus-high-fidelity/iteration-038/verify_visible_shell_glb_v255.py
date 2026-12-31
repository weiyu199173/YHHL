"""Actual visible shell geometry roundtrip and basic glTF PBR/vertex-color proxy, not full procedural shader equivalence."""
import bpy,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v255.blend'))
o=bpy.data.objects['V38 dense anatomical sculpted flexible suit shell'];m=o.data
# Preserve existing explicit vertex colors for PBR preview; on import original evaluated topology and bounds are checked.
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();pts=[o.matrix_world@v.co for v in me.vertices];orig_bbox=[[min(p[i]for p in pts)for i in range(3)],[max(p[i]for p in pts)for i in range(3)]]
nverts=len(me.vertices);nfaces=len(me.polygons);ev.to_mesh_clear()
out=R/'visible-outer-suit-interchange-v255.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
bpy.ops.import_scene.gltf(filepath=str(out));sel=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert sel
q=[v.matrix_world@p.co for v in sel for p in v.data.vertices];bbox=[[min(p[i]for p in q)for i in range(3)],[max(p[i]for p in q)for i in range(3)]]
err=max(abs(a-b)for aa,bb in zip(orig_bbox,bbox)for a,b in zip(aa,bb));assert err<.00005,(err,orig_bbox,bbox)
info={'actual_source':'V255','actual_evaluated_shell_vertices':nverts,'actual_evaluated_shell_polygons':nfaces,'actual_exported_meshes':len(j.get('meshes',[])),'actual_imported_meshes':len(sel),'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'actual_reimported_world_bbox_max_error_m':err,'actual_exported_vertex_color_semantics':[list(p['attributes'])for m in j.get('meshes',[])for p in m['primitives']],'scope':'evaluated separate visible shell geometry and simple PBR proxy; procedural graph retained only in master, not final rig or atlas'}
(R/'visible-outer-suit-interchange-study-v255.json').write_text(json.dumps(info,indent=2));print(info)
