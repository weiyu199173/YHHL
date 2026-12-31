import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v59.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
bt=tree(body);gt=tree(gar)
def signed_and_normal(p):
 # The continuous base body is manifold; fitted fabric shell is a real offset surface, but partial near edges.
 q,n,k,d=bt.find_nearest(p)
 if q is None:return 1.,Vector()
 sd=(p-q).dot(n)
 a,m,i,dist=gt.find_nearest(p)
 if a is not None and n.dot(m)>.55 and dist<.045:
  g=(p-a).dot(m)
  if g<sd:sd=g;n=m
 return float(sd),n.normalized()
def vals(o):
 v=[signed_and_normal(o.matrix_world@p.co)[0] for p in o.data.vertices]
 return {'min_mm':1000*min(v),'p10_mm':1000*float(np.percentile(v,10)),'median_mm':1000*float(np.median(v)),'inside_points':sum(x<-.0002 for x in v),'points':len(v)}
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament']
 group=[o for o in col.objects if not o.hide_render and o.type=='MESH' and o.name.startswith(tag+' V46 arched asymmetric layered shoulder | ')]
 assert len(group)==11
 upper=next(o for o in group if 'upper_scarlet_sculpt' in o.name)
 before=vals(upper);maxdelta=0;iterations=0
 for step in range(3):
  P=[upper.matrix_world@v.co for v in upper.data.vertices];D=[];nn=KDTree(len(P))
  for i,p in enumerate(P):
   sd,n=signed_and_normal(p);d=max(0,min(.018,.0013-sd));D.append(n*d*.84);nn.insert(p,i)
  nn.balance()
  if max(v.length for v in D)<.00015:break
  # Coherent correction field propagated to every independent ornament, preserving shared edges and offset laminae.
  def delta(p):
   hit=nn.find_n(p,8)
   w=[1/(dist*dist+.0007**2) for q,i,dist in hit]
   return sum((D[i]*a for (q,i,dist),a in zip(hit,w)),Vector())/sum(w)
  for o in group:
   if o.data.users>1:o.data=o.data.copy()
   inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    p=o.matrix_world@v.co;dv=delta(p);v.co=inv@(p+dv);maxdelta=max(maxdelta,dv.length)
   o.data.update()
  for o in col.objects:
   if o.hide_render or o.type!='CURVE' or not o.name.startswith(tag+' V44 '):continue
   inv=o.matrix_world.inverted()
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);q,i,d=nn.find(p)
     if d>.024:continue
     wt=max(0,1-d/.024)**2;v.co=(*(inv@(p+delta(p)*wt)),1)
  bpy.context.view_layer.update();iterations+=1
 after=vals(upper)
 stats[tag]={'upper_cap_surface_clearance_before':before,'upper_cap_surface_clearance_after':after,'corrected_group_meshes':len(group),'max_single_iteration_displacement_mm':maxdelta*1000,'iterations':iterations}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v60-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v60.blend'),compress=True)
(R/'shoulder-fit-study-v60.json').write_text(json.dumps({'sides':stats,'caveat':'Nearest-surface sample estimate, not full collision check or mechanical function.','draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V60 actual shoulder close inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.78,-1.13,.14);cam.rotation_euler=(Vector((0,-.02,-.18))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.69;s.camera=cam;s.render.resolution_x=880;s.render.resolution_y=1000;s.cycles.samples=38;s.render.filepath=str(R/'v60-shoulder.png');bpy.ops.render.render(write_still=True)
