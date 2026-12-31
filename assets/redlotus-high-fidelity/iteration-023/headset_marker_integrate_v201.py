import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v200.blend'));s=bpy.context.scene
# Original side image has a small scarlet dot on the outer black earcup, beside its central disc.
# V196 actual profile rays identified true disc housing at y=-.018,z=.139m.
# Fit independent original Bob cosmetic marker, keeping actual existing earcup/rim/cable/crescent unchanged.
D=bpy.context.evaluated_depsgraph_get();stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 support=s.objects[tag+' independent round earcup | disc_housing'];col=support.users_collection[0];ev=support.evaluated_get(D);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/headset-side-marker-v201.glb'));new=[o for o in s.objects if o not in before];parts=[]
 for ob in new:
  if ob.type!='MESH':continue
  name=ob.name;M=ob.matrix_world.copy();out=[];miss=0;surfx=[]
  for v in ob.data.vertices:
   p=M@v.co;y=-.019+p.x*.76;z=.142+p.y*.76
   q,n,i,d=T.ray_cast(Vector((sg*.55,y,z)),Vector((-sg,0,0)))
   if q is None:miss+=1;continue
   surfx.append(q.x);out.append(q+Vector((sg*(.00065+p.z*.80),0,0)))
  assert miss==0,(tag,name,miss,len(out))
  assert max(surfx)-min(surfx)<.013,(tag,name,max(surfx)-min(surfx))
  ob.parent=None;ob.matrix_world=Matrix.Identity(4)
  for v,p in zip(ob.data.vertices,out):v.co=p
  ob.data.update();ob.name=f'{tag} V201 independent Bob conformal red earcup cosmetic marker | '+name
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);parts.append({'name':ob.name,'actual_support_points':len(out),'actual_support_misses':0,'actual_support_depth_range_mm':(max(surfx)-min(surfx))*1000})
 for ob in new:
  if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
 assert len(parts)==4;stats[tag]={'actual_support':support.name,'separate_parts':parts}
bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get()
for sg,tag in [(1,'R'),(-1,'L')]:
 ok,p,n,i,o,M=s.ray_cast(D,Vector((sg*.55,-.019,.142)),Vector((-sg,0,0)));stats[tag]['actual_scene_side_ray_hit']=o.name if ok else None
 assert ok and 'V201 independent' in o.name,(tag,o)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v201-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v201.blend'),compress=True)
(R/'headset-marker-study-v201.json').write_text(json.dumps({'actual_sides':stats,'original_earcup_case_disc_rings_silver_crescent_and_cables_unchanged':True,'draft_not_accepted':True},indent=2))
