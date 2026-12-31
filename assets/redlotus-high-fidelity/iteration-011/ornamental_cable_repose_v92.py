import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v91.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
support={}
for sg,tag in [(1,'R'),(-1,'L')]:
 support[sg]=[tree(s.objects[tag+' independent round earcup | '+n]) for n in ('case','disc_housing','inner_gasket')]
def hit(sg,y,z):
 P=[]
 for t in support[sg]:
  p,n,k,d=t.ray_cast(Vector((sg*.45,y,z)),Vector((-sg,0,0)))
  if p is not None:P.append(p)
 return max(P,key=lambda p:sg*p.x) if P else None
names=['High elegant upper loop','Wide diagonal rear loop','Lower loose diagonal sweep','Opposite deep wrap']
# Re-route the decorative red strings toward the rear rim so the central round audio ornament remains visually clear.
locations=[(.018,.201),(.030,.180),(.028,.151),(.017,.135)]
results={}
for j,name in enumerate(names):
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='BEZIER'
 points=sp.bezier_points;inv=o.matrix_world.inverted();changed=[];mounts=[]
 for k,idx in enumerate((0,len(points)-1)):
  p=o.matrix_world@points[idx].co;sg=1 if p.x>0 else -1;ny,nz=locations[j];q=hit(sg,ny,nz)
  if q is None:q=hit(sg,ny-.007,nz)
  assert q is not None,(name,sg)
  q.x+=sg*.0033
  adj=1 if idx==0 else len(points)-2;a=o.matrix_world@points[adj].co
  # At departure, guide bends behind the cup in the side view, instead of traversing the central disc.
  a.y=max(a.y,ny+.036);a.x=sg*max(sg*a.x,sg*q.x+.023)
  points[idx].co=inv@q;points[adj].co=inv@a
  points[idx].handle_left_type=points[idx].handle_right_type='AUTO';points[adj].handle_left_type=points[adj].handle_right_type='AUTO'
  d=(a-q).normalized()
  # Move each previously separate real cosmetic fitting by its original endpoint proximity.
  for kind in ('end grommet','polished small connection collar'):
   objs=[x for x in col.objects if not x.hide_render and x.name.startswith(name+' '+kind)]
   assert len(objs)==2,(name,kind,len(objs));f=min(objs,key=lambda x:(x.matrix_world.translation-p).length)
   target=q if kind=='end grommet' else q+d*.004
   f.location=target;f.rotation_euler=d.to_track_quat('Z','Y').to_euler();mounts.append(f.name)
  changed.append({'old':list(p),'new':list(q),'mm_displacement':(q-p).length*1000})
 results[name]={'endpoints':changed,'separate_fittings':mounts}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v92-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v92.blend'),compress=True)
(R/'ornamental-cable-study-v92.json').write_text(json.dumps({'actual_reposed_Bezier_curves':results,'surface_support':'actual evaluated cosmetic earcup side meshes','draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V92 true side head inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.0,-.02,.16);c.rotation_euler=(Vector((0,0,.16))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=25;s.render.filepath=str(R/'v92-side-head-study.png');bpy.ops.render.render(write_still=True)
