import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v177.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
stats={}
# Source front torso has darker low-profile harness ornamentation; older repeated silver squares
# appear disproportionately bright on real V171/V175. Replace only old bright covers while
# preserving actual carbon coupler support, upper original complex chest fittings and straps.
for tag in ['L','R']:
 res=[]
 for i in (1,2,3):
  suffix=f'.{i:03d}';old=s.objects[tag+' bright coupler clasp'+suffix];base=s.objects[tag+' harness sculpted coupler'+suffix];assert not old.hide_render and not base.hide_render;col=base.users_collection[0];T=tree(base);C=center(old)
  p,n,k,d=T.ray_cast(Vector((C.x,-.7,C.z)),Vector((0,1,0)))
  if p is None:p,n,k,d=T.find_nearest(C)
  assert p is not None
  n=n.normalized()
  if n.y>0:n=-n
  v=Vector((0,0,1));v=(v-n*v.dot(n)).normalized();u=v.cross(n).normalized()
  A=Matrix.Translation(p+n*.0011)@Matrix((u,v,n)).transposed().to_4x4()@Matrix.Rotation(math.radians((6 if tag=='R' else -6)*(i-2)),4,'Z')
  before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/harness-cap-v178.glb'));new=[o for o in s.objects if o not in before];parts=[]
  for o in new:
   if o.type!='MESH':continue
   name=o.name;M=o.matrix_world.copy();o.parent=None;o.matrix_world=A@M;o.name=f'{tag} V178 independent rounded Bob cosmetic harness cover {i} | '+name
   for c in tuple(o.users_collection):c.objects.unlink(o)
   col.objects.link(o);parts.append(o)
  for o in new:
   if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
  assert len(parts)==4
  hide(old);res.append({'actual_old_cover':old.name,'actual_carbon_support':base.name,'actual_support_point':list(p),'actual_new_independent_parts':len(parts)})
 stats[tag]=res
# The separate lower silver chest squares still exist as their own parts but should not read as
# four bright blocks. Preserve actual geometry, change only per-object material finish.
tint=[]
for tag in ['R','L']:
 for i in (2,3):
  o=s.objects[f'{tag} silver chest clasp.{i:03d}'];m=o.data.materials[0].copy();m.name=f'V178 subdued actual lower chest decorative clasp {tag} {i}';b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.135,.164,.182,1);b.inputs['Metallic'].default_value=.49;b.inputs['Roughness'].default_value=.43;o.data.materials[0]=m;tint.append(o.name)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v178-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v178.blend'),compress=True);(R/'harness-caps-study-v178.json').write_text(json.dumps({'actual_sides':stats,'actual_archived_bright_covers':6,'actual_new_independent_Bob_meshes':24,'actual_lower_clasps_finish_only':tint,'original_harness_and_upper_chest_parts_unchanged':True,'draft_not_accepted':True},indent=2))
