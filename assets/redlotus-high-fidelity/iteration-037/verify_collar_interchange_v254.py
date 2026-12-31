"""Actual nine independent new mesh parts roundtrip; native hard-surface source preserved."""
import bpy,json,hashlib,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v254.blend'))
char=bpy.data.collections['RED LOTUS • editable character'];parts=sorted([o for o in char.all_objects if o.name.startswith('V254 collar bezel ')],key=lambda o:o.name)
assert len(parts)==9 and all(o.type=='MESH' for o in parts)
def bbox(o):
 a=[o.matrix_world@v.co for v in o.data.vertices];return [[min(v[i]for v in a)for i in range(3)],[max(v[i]for v in a)for i in range(3)]]
d={o.name:{'verts':len(o.data.vertices),'polys':len(o.data.polygons),'world_bbox':bbox(o)}for o in parts}
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];out=R/'collar-rims-interchange-v254.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==9
bpy.ops.import_scene.gltf(filepath=str(out));sel=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(sel)==9
for o in sel:
 k=o.name.split('.')[0];ref=d[k];err=max(abs(a-b)for x,y in zip(bbox(o),ref['world_bbox'])for a,b in zip(x,y));assert err<1e-5
 ref['actual_reimported_bbox_error_m']=err;ref['actual_reimported_vertex_count']=len(o.data.vertices)
info={'actual_source':'V254','actual_native_mesh_objects':len(parts),'actual_reimported_objects':len(sel),'objects':d,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'independent decorative collar bezels and inlays geometry/PBR roundtrip; not full rig or final LOD'}
(R/'collar-rims-interchange-study-v254.json').write_text(json.dumps(info,indent=2));print(info)
