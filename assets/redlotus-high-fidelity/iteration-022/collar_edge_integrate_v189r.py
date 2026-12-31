import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v188.blend'));s=bpy.context.scene
o=s.objects['Independent twin-circular collar | center_panel'];col=o.users_collection[0];assert not o.hide_render
D=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(D);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear()
# Actual original neck trim reaches around the three central ornamental rings.
# Conform the separately authored Bob decorative parts to real center-panel surface,
# not the rings or the skin. Retain all existing neck/ornament geometry.
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/collar-edge-v189.glb'));new=[q for q in s.objects if q not in before];parts=[]
for ob in new:
 if ob.type!='MESH':continue
 name=ob.name;M=ob.matrix_world.copy();pts=[];miss=0
 for v in ob.data.vertices:
  p=M@v.co;x=p.x*.93;z=p.y*.98+.0008
  q,n,i,d=T.ray_cast(Vector((x,-.45,z)),Vector((0,1,0)))
  if q is None:miss+=1;continue
  pts.append(q+Vector((0,-(.00050+p.z*.80),0)))
 assert miss==0,(name,miss,len(pts))
 ob.parent=None;ob.matrix_world=Matrix.Identity(4)
 for v,p in zip(ob.data.vertices,pts):v.co=p
 ob.data.update();ob.name='V189 separate Bob conformal neck decorative trim | '+name
 for c in tuple(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);parts.append({'name':ob.name,'real_supported_vertices':len(pts),'support_misses':0})
for ob in new:
 if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
print('Actual imported parts',parts,flush=True)
assert len(parts)==7
bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get();hits=[]
for x,z in [(-.013,.013),(.013,-.014)]:
 ok,p,n,i,hit,M=s.ray_cast(D,Vector((x,-.45,z)),Vector((0,1,0)));hits.append(hit.name if ok else None)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v189-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v189.blend'),compress=True)
(R/'collar-edge-study-v189.json').write_text(json.dumps({'actual_source_panel':o.name,'actual_independent_Bob_parts':parts,'actual_scene_front_ray_hits':hits,'existing_panels_rings_skin_and_harness_unchanged':True,'draft_not_accepted':True},indent=2))
