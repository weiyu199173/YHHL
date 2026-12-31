import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();o=bpy.data.objects['Separate organic eyes'];me=o.data
assert not o.modifiers and not me.shape_keys
groups=json.loads((R/'eye-optics-inventory-v244.json').read_text())['components']
assert len(groups)==4 and sorted(len(g['indices'])for g in groups)==[256,256,276,276]
fc=next(c for c in o.users_collection if c.name.startswith('01 Face'))
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
uv=me.uv_layers['NativeUV'];made={};stats=[]
for side in ('L','R'):
 gs=[g for g in groups if (g['mean'][0]<0)==(side=='L')];assert len(gs)==2
 inner=next(g for g in gs if len(g['indices'])==276)
 pivot=Vector(tuple((a+b)/2 for a,b in zip(inner['min'],inner['max'])))
 for g in gs:
  ids=sorted(g['indices']);idset=set(ids);index={i:j for j,i in enumerate(ids)}
  polys=[p for p in me.polygons if all(i in idset for i in p.vertices)];assert polys
  slot={p.material_index for p in polys};assert len(slot)==1
  kind='inner globe' if len(ids)==276 else 'outer cornea'
  assert slot==({0}if kind=='inner globe' else {1})
  nm=bpy.data.meshes.new('V244 native isolated '+side+' '+kind);nm.from_pydata([o.matrix_world@me.vertices[i].co-pivot for i in ids],[],[tuple(index[i]for i in p.vertices)for p in polys]);nm.update()
  nu=nm.uv_layers.new(name='NativeUV')
  for p,q in zip(nm.polygons,polys):
   for li,lj in zip(p.loop_indices,q.loop_indices):nu.data[li].uv=uv.data[lj].uv
   p.use_smooth=q.use_smooth
  nm.materials.append(me.materials[next(iter(slot))])
  ob=bpy.data.objects.new(nm.name,nm);fc.objects.link(ob);ob.location=pivot
  made[side,kind]=ob
  bpy.context.view_layer.update()
  err=max((ob.matrix_world@nm.vertices[j].co-o.matrix_world@me.vertices[i].co).length for i,j in index.items())
  uv_err=max((nu.data[li].uv-uv.data[lj].uv).length for p,q in zip(nm.polygons,polys)for li,lj in zip(p.loop_indices,q.loop_indices))
  assert err<1e-7 and uv_err<1e-7,(err,uv_err)
  stats.append({'object':ob.name,'native_component_vertices':len(ids),'native_polygons':len(polys),'native_material':nm.materials[0].name,'actual_world_geometry_max_error_m':err,'actual_uv_max_error':uv_err,'common_provisional_gaze_pivot_world_m':list(pivot)})
 for child,parent in [(made[side,'outer cornea'],made[side,'inner globe'])]:
  world=child.matrix_world.copy();child.parent=parent;child.matrix_world=world
  bpy.context.view_layer.update();assert max(abs(a-b)for r1,r2 in zip(world,child.matrix_world)for a,b in zip(r1,r2))<1e-7
archive.objects.link(o)
for c in list(o.users_collection):
 if c!=archive:c.objects.unlink(o)
o.hide_render=True;o.hide_viewport=True
info={'parent':'V243','actual_native_component_count':len(made),'actual_split_vertices':sum(x['native_component_vertices']for x in stats),'actual_split_polygons':sum(x['native_polygons']for x in stats),'original_merged_eye_archived':o.name,'actual_independent_eye_pivot_pairs':2,'optics_materials_unchanged':True,'actual_parts':stats,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v244.blend'),compress=True);(R/'eye-layer-split-study-v244.json').write_text(json.dumps(info,indent=2));print(info)
