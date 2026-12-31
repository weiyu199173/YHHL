import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v136.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
old=s.objects['Rear waist bright silver central clasp'];old2=s.objects['Rear silver clasp inset dark edge'];carrier=s.objects['Rear waist central black carrier'];C=center(old);col=next(c for c in old.users_collection if c!=arch)
assert not old.hide_render and not old2.hide_render and not carrier.hide_render
hide(old);hide(old2);T=tree(carrier);hit,n,k,d=T.ray_cast(Vector((C.x,1,C.z)),Vector((0,-1,0)));assert hit is not None
axis=Vector((0,1,0));u=Vector((-1,0,0));v=axis.cross(u).normalized();M=Matrix.Translation(hit+axis*.002)@Matrix((u,v,axis)).transposed().to_4x4()
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/rear-belt-ornament-v137.glb'));new=[o for o in s.objects if o not in before];out=[]
for ob in new:
 if ob.type!='MESH':continue
 name=ob.name;mw=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=M@mw;ob.name='V137 independent Bob rear waist cosmetic clasp | '+name
 for c in tuple(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);out.append(ob.name)
for ob in new:
 if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
assert len(out)==8
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v137-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v137.blend'),compress=True)
(R/'rear-belt-study-v137.json').write_text(json.dumps({'actual_new_independent_Bob_meshes':out,'previous_visible_clasp_layers_archived':[old.name,old2.name],'actual_support_anchor':list(hit),'original_carrier_retained':True,'cosmetic_only':True,'draft_not_accepted':True},indent=2))
