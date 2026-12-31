import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v157.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];belt=s.objects['Complete fitted waist belt'];col=belt.users_collection[0]
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Actual torso camera rays show old stepped cases 1/2 blocking several parts of genuine rounded pouches.
# Source silhouette has continuous rounded charcoal compartments, not three stacked bright cubes.
old=[o for o in s.objects if not o.hide_render and o.name.startswith(('L ','R ')) and any(k in o.name for k in ('stepped belt angular case','brushed metal inlaid belt upper cap','belt vivid red marker','belt side rib'))]
assert len(old)==36,len(old)
old2=[o for o in s.objects if not o.hide_render and o.name.startswith('V107 asymmetric subtle decorative waist clasp')]
assert len(old2)==5,len(old2)
C=sum([old2[0].matrix_world@Vector(v) for v in old2[0].bound_box],Vector())/8
dg=bpy.context.evaluated_depsgraph_get();ev=belt.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
p,n,i,d=T.ray_cast(Vector((C.x,-.7,C.z)),Vector((0,1,0)));assert p is not None
axis=Vector((0,-1,0));u=Vector((1,0,0));v=axis.cross(u).normalized();B=Matrix((u,v,axis)).transposed().to_4x4()
# Shape follows actual belt surface, slanted toward upper right as illustrated in source.
A=Matrix.Translation(p+axis*.0018)@B@Matrix.Rotation(math.radians(19),4,'Z')@Matrix.Diagonal((1.06,.84,.92,1))
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/waist-clasp-v158.glb'));new=[o for o in s.objects if o not in before];parts=[]
for o in new:
 if o.type!='MESH':continue
 name=o.name;M=o.matrix_world.copy();o.parent=None;o.matrix_world=A@M;o.name='V158 independent rounded Bob front waist cosmetic clasp | '+name
 for c in tuple(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);parts.append(o)
for o in new:
 if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert len(parts)==7
for o in old+old2:hide(o)
bpy.context.view_layer.update()
pouches=[o for o in s.objects if not o.hide_render and 'V29 curved independent decorative waist pouch' in o.name]
assert len(pouches)==22
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v158-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v158.blend'),compress=True)
(R/'waist-clasp-study-v158.json').write_text(json.dumps({'actual_archived_old_step_belt_parts':len(old),'actual_archived_old_center_clasp':len(old2),'actual_rounded_original_waist_pouch_parts_preserved':len(pouches),'new_independent_Bob_cosmetic_meshes':len(parts),'actual_belt_mount_intersection':list(p),'old_clasp_center':list(C),'actual_original_belt_retained':True,'draft_not_accepted':True},indent=2))
