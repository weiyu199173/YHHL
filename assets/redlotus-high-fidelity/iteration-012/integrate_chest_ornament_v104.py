import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v102.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 hidden=[]
 for o in list(col.objects):
  if not o.hide_render and o.name.startswith(tag+' V76 fitted curved upper harness ornament | '):hidden.append(o.name);hide(o)
 assert len(hidden)==7
 # Actual red garment / existing shoulder harness as support. Slightly asymmetric original source charm size.
 trees=[tree(body),tree(gar)]
 for o in col.objects:
  if not o.hide_render and o.type=='MESH' and o.name.startswith(tag+' ') and any(k in o.name for k in ('V47 actual corrugated fitted upper harness band','fitted front harness')):trees.append(tree(o))
 x=sg*(.076 if sg>0 else .079);z=-.099 if sg>0 else -.093
 hits=[]
 for tr in trees:
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:hits.append(p)
 assert hits
 p=min(hits,key=lambda p:p.y);axis=Vector((sg*.16,-.982,.07)).normalized();p+=axis*.005
 u=Vector((1,.00,sg*(.46 if sg>0 else .59)));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u).normalized()
 basis=Matrix((u,v,axis)).transposed().to_4x4()
 scale=.91 if sg>0 else 1.06
 T=Matrix.Translation(p)@basis@Matrix.Diagonal((scale,scale,scale,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/chest-ornament-v103.glb'));new=[o for o in s.objects if o not in before];count=0
 for o in new:
  if o.type!='MESH':continue
  name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=T@mw;o.name=tag+' V104 individual asymmetrical decorative chest clasp | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);count+=1
 for o in new:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert count==10,(tag,count)
 stats[tag]={'previous_7_part_small_clasp_hidden':hidden,'new_independent_Bob_parts':count,'actual_garment_point':list(p),'asymmetric_scale':scale}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v104-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v104.blend'),compress=True)
(R/'chest-ornament-study-v104.json').write_text(json.dumps({'stats':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V104 real upper jacket inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.24,-1.08,.01);cam.rotation_euler=(Vector((0,-.02,-.22))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.63;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1000;s.cycles.samples=30;s.render.filepath=str(R/'v104-chest.png');bpy.ops.render.render(write_still=True)
