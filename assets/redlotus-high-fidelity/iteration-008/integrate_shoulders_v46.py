import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v44.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def bbox(o):
 v=[o.matrix_world@Vector(p) for p in o.bound_box];return [[min(q[i] for q in v),max(q[i] for q in v)] for i in range(3)]
bt=tree(body);gt=tree(s.objects['V38 dense anatomical sculpted flexible suit shell']);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];hidden=0
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('V20 detachable layered red shoulder','V28 fitted angular shoulder','V28 precision curved silver border','V28 fitted sleeve shoulder')):
   hide(o);hidden+=1
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/shoulder-arch-v45.glb'));objs=[o for o in s.objects if o not in before]
 A=Matrix.Translation(Vector((sg*.151,.012,-.070)))@Matrix.Diagonal((sg*1.045,1.05,1.02,1))
 new={}
 for o in objs:
  if o.type!='MESH':continue
  name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=A@mw;o.name=tag+' V46 arched asymmetric layered shoulder | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);new[name]=o
 for o in objs:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert len(new)==11,len(new)
 shell=new['upper_scarlet_sculpt'];clear=[]
 # Signed nearest test on actual underlying flexible surface; keep original rigid component group together.
 for v in shell.data.vertices:
  P=shell.matrix_world@v.co;p,n,k,d=bt.find_nearest(P)
  if p is not None:clear.append(float((P-p).dot(n)))
 # modest uniform local lift if lower edges of shell intrude on body. Preserve common mount and all trim alignment.
 signed_p10=float(np.percentile(clear,10)) if clear else 0.;lift=max(0,min(.005,-signed_p10+.0010))
 if lift>.0001:
  for o in new.values():o.location+=Vector((sg*.55*lift,0,.84*lift))
 bpy.context.view_layer.update()
 st=tree(shell);delta_list=[]
 # Preserve V44 curved purely decorative cable sweep; place previous first anchor accurately onto new shoulder surface.
 for o in list(col.objects):
  if o.hide_render or o.type!='CURVE' or not o.name.startswith(tag+' V44 '):continue
  if not ('silver upper shoulder curved sweep' in o.name or 'dark rear sleeve free decorative arc' in o.name):continue
  for sp in o.data.splines:
   P=o.matrix_world@Vector(sp.points[0].co[:3]);p,n,k,d=st.find_nearest(P)
   if p is None:continue
   delta=p+n*.0018-P
   for i,v in enumerate(sp.points):
    a=max(0.,1-i/max(1,int(len(sp.points)*.18)))**2
    q=o.matrix_world@Vector(v.co[:3])+delta*a;v.co=(* (o.matrix_world.inverted()@q),1)
   delta_list.append(delta.length)
   if 'silver upper shoulder' in o.name:
    ring=s.objects.get(tag+' V44 decorative end trim start 0')
    if ring:ring.location+=delta
 stats[tag]={'bob_independent_laminate_meshes':len(new),'old_shoulder_pieces_hidden':hidden,'body_signed_clearance_percentile10_mm_before_uniform_lift':signed_p10*1000,'uniform_lift_mm':lift*1000,'cable_beginpoints_refit':len(delta_list),'new_upper_world_bounds':bbox(shell)}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v46-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v46.blend'),compress=True)
(R/'shoulder-study-v46.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
# Real close shoulder/upper body inspection, same physical studio.
d=bpy.data.cameras.new('V46 shoulder inspection');cam=bpy.data.objects.new('V46 shoulder inspection',d);s.collection.objects.link(cam);cam.location=(.65,-1.0,.1);cam.rotation_euler=(Vector((0,-.025,-.22))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.77;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=36;s.render.filepath=str(R/'v46-upper.png');bpy.ops.render.render(write_still=True)
