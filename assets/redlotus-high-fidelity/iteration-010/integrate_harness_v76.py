import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v74r.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell'];col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def ctr(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 hidden=[]
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  n=o.name.lower()
  if any(k in n for k in ('upper shoulder clasp black body','upper silver beveled clasp face','upper clasp miniature fastener','upper clasp tiny circular red center')):
   hide(o);hidden.append(o.name)
 # Existing older repeated block and coupler faces at the upper middle overlap the source-style actual round connector.
 for name in [tag+' silver chest clasp',tag+' bright coupler clasp',tag+' harness sculpted coupler']:
  o=s.objects.get(name)
  if o and not o.hide_render:hide(o);hidden.append(o.name)
 trees=[tree(body),tree(shell)]
 for o in col.objects:
  if o.hide_render or o.type!='MESH' or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('V47 actual corrugated fitted upper harness band','fitted front harness')):trees.append(tree(o))
 x=sg*(.078 if sg==1 else .080);z=-.109 if sg==1 else -.103
 hits=[]
 for tr in trees:
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:hits.append((p,n))
 assert hits
 p,n=min(hits,key=lambda q:q[0].y);axis=Vector((sg*.10,-.98,.08)).normalized();p+=axis*.0040
 T=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()@Matrix.Rotation(-sg*(.42 if sg>0 else .29),4,'Z')@Matrix.Diagonal((1.03,.93,.90,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/harness-clasp-v75.glb'));objs=[o for o in s.objects if o not in before];ct=0
 for o in objs:
  if o.type!='MESH':continue
  name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=T@mw;o.name=tag+' V76 fitted curved upper harness ornament | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);ct+=1
 for o in objs:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert ct==7
 stats[tag]={'old_repeat_blocks_hidden':hidden,'new_editable_meshes':ct,'actual_harness_surface_mount':list(p)}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v76-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v76.blend'),compress=True)
(R/'harness-clasp-study-v76.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V76 real upper jacket and harness');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.24,-1.08,.01);cam.rotation_euler=(Vector((0,-.02,-.22))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.63;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1000;s.cycles.samples=32;s.render.filepath=str(R/'v76-clasp.png');bpy.ops.render.render(write_still=True)
