"""Verify actual curve-derived independent facial-detail meshes, not placeholders, via real GLB roundtrip."""
import bpy,json,hashlib,struct
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v252.blend'))
char=bpy.data.collections['RED LOTUS • editable character'];wanted=[o for o in char.all_objects if o.name.startswith(('V250 balanced surface-rooted brow','V249 L actual','V249 R actual','V249 L separate','V249 R separate','V250 L actual aperture','V250 R actual aperture'))]
assert len(wanted)==10,[(o.name,o.type) for o in wanted]
dg=bpy.context.evaluated_depsgraph_get();bpy.ops.object.select_all(action='DESELECT');proof=bpy.data.collections.new('V250 temporary mesh export proof');bpy.context.scene.collection.children.link(proof)
def bounds(o):
 v=[o.matrix_world@p.co for p in o.data.vertices]
 return [[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]
orig={};objs=[]
for k,o in enumerate(sorted(wanted,key=lambda o:o.name)):
 e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
 q=bpy.data.objects.new(f'V250_export_{k:02d}',m);proof.objects.link(q);q.matrix_world=o.matrix_world;objs.append(q);q.select_set(True)
 orig[q.name]={'native_curve_object':o.name,'actual_native_splines':len(o.data.splines),'evaluated_mesh_vertices':len(m.vertices),'evaluated_mesh_polygons':len(m.polygons),'evaluated_world_bbox':bounds(q)}
 assert len(m.vertices)>5 and len(m.polygons)>0
bpy.context.view_layer.objects.active=objs[0];out=R/'brow-lid-lash-interchange-v252.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==10
bpy.ops.import_scene.gltf(filepath=str(out));sel=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(sel)==10
for o in sel:
 name=o.name.split('.')[0];ref=orig[name];bb=bounds(o);err=max(abs(a-b) for aa,bb2 in zip(bb,ref['evaluated_world_bbox']) for a,b in zip(aa,bb2));assert err<1e-5,(o.name,err)
 ref['actual_reimported_mesh_vertices']=len(o.data.vertices);ref['actual_reimported_bbox_max_error_m']=err
info={'actual_source':'V252','actual_native_curve_objects':10,'actual_exported_mesh_objects':len(j['meshes']),'actual_reimported_mesh_objects':len(sel),'objects':orig,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'temporary evaluated mesh export of native independent curves; not a welded character or finalized runtime LOD; original editable curve splines retained in master; no source images used'}
(R/'brow-lid-lash-interchange-study-v252.json').write_text(json.dumps(info,indent=2));print(info)
