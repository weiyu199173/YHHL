import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v194.blend'));s=bpy.context.scene
shell=s.objects['V38 dense anatomical sculpted flexible suit shell'];D=bpy.context.evaluated_depsgraph_get();ev=shell.evaluated_get(D);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
# The source side shows a small dark inset under the curved scarlet shoulder shell.
# Verified actual V192 profile rays identify exposed red sleeve, y≈.012, z≈-.102m.
# Fit three independent original Bob decorative meshes below the hard shoulder,
# preserving all original rigid red/silver shell and the flexible sleeve.
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 support=next(o for o in s.objects if not o.hide_render and o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'));col=support.users_collection[0]
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/shoulder-side-inset-v195.glb'));new=[o for o in s.objects if o not in before];parts=[]
 for ob in new:
  if ob.type!='MESH':continue
  name=ob.name;M=ob.matrix_world.copy();out=[];miss=0
  for v in ob.data.vertices:
   p=M@v.co;y=.014+sg*p.x*.94;z=-.105+p.y*.93
   q,n,i,d=T.ray_cast(Vector((sg*.75,y,z)),Vector((-sg,0,0)))
   if q is None:miss+=1;continue
   out.append(q+Vector((sg*(.00085+p.z*.86),0,0)))
  assert miss==0,(tag,name,miss,len(out))
  ob.parent=None;ob.matrix_world=Matrix.Identity(4)
  for v,p in zip(ob.data.vertices,out):v.co=p
  ob.data.update();ob.name=f'{tag} V195 independent conformal Bob shoulder underside decorative inset | '+name
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);parts.append({'name':ob.name,'actual_support_points':len(out),'actual_support_misses':0})
 for ob in new:
  if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
 assert len(parts)==3;stats[tag]={'actual_support':shell.name,'separate_parts':parts}
bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get()
for sg,tag in [(1,'R'),(-1,'L')]:
 ok,p,n,i,o,M=s.ray_cast(D,Vector((sg*.75,.014,-.105)),Vector((-sg,0,0)));stats[tag]['actual_scene_side_ray_hit']=o.name if ok else None
 assert ok and 'V195 independent' in o.name,(tag,o)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v195-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v195.blend'),compress=True)
(R/'shoulder-side-inset-study-v195.json').write_text(json.dumps({'actual_sides':stats,'original_rigid_shell_and_flexible_sleeve_unchanged':True,'draft_not_accepted':True},indent=2))
