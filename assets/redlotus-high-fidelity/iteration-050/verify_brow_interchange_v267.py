"""Verify actual curve-derived independent facial-detail meshes, not placeholders, via real GLB roundtrip."""
import bpy,json,hashlib,struct
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v267.blend'))
char=bpy.data.collections['RED LOTUS • editable character'];wanted=[o for o in char.all_objects if o.name.startswith('V267 natural groomed brow')]
assert len(wanted)==2
dg=bpy.context.evaluated_depsgraph_get();bpy.ops.object.select_all(action='DESELECT');proof=bpy.data.collections.new('V267 temporary mesh export proof');bpy.context.scene.collection.children.link(proof)
def bounds(o):
 v=[o.matrix_world@p.co for p in o.data.vertices]
 return [[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]
orig={};objs=[]
for k,o in enumerate(sorted(wanted,key=lambda o:o.name)):
 e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
 q=bpy.data.objects.new(f'V267_export_{k:02d}',m);proof.objects.link(q);q.matrix_world=o.matrix_world;objs.append(q);q.select_set(True)
 orig[q.name]={'native_curve_object':o.name,'actual_native_splines':len(o.data.splines),'evaluated_mesh_vertices':len(m.vertices),'evaluated_mesh_polygons':len(m.polygons),'evaluated_world_bbox':bounds(q)}
 assert len(m.vertices)>5 and len(m.polygons)>0
bpy.context.view_layer.objects.active=objs[0];out=R/'brow-groom-interchange-v267.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==2
bpy.ops.import_scene.gltf(filepath=str(out));sel=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(sel)==2
for o in sel:
 name=o.name.split('.')[0];ref=orig[name];bb=bounds(o);err=max(abs(a-b) for aa,bb2 in zip(bb,ref['evaluated_world_bbox']) for a,b in zip(aa,bb2));assert err<1e-5,(o.name,err)
 ref['actual_reimported_mesh_vertices']=len(o.data.vertices);ref['actual_reimported_bbox_max_error_m']=err
info={'actual_source':'V267','actual_native_curve_objects':2,'actual_exported_mesh_objects':len(j['meshes']),'actual_reimported_mesh_objects':len(sel),'objects':orig,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'temporary evaluated mesh export of native independent curves; not a welded character or finalized runtime LOD; original editable curve splines retained in master; no source images used'}
(R/'brow-groom-interchange-study-v267.json').write_text(json.dumps(info,indent=2));print(info)
