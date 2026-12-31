import bpy,json,math,random,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd()
body=bpy.data.objects['Continuous organic body and flexible suit']
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg)
me=ev.to_mesh(); M=body.matrix_world
verts=[M@v.co for v in me.vertices]; polys=[tuple(p.vertices) for p in me.polygons]
bvh=BVHTree.FromPolygons(verts,polys,all_triangles=False);ev.to_mesh_clear()
char=bpy.data.collections['RED LOTUS • editable character']
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
old=[o for o in char.all_objects if o.name=='Independent brows' or 'separate real individual eyebrow hairs' in o.name or 'V71 individual fine actual brow shafts' in o.name]
assert len(old)==5,len(old)
target=next(c for c in old[0].users_collection if c!=archive)
for o in old:
 archive.objects.link(o)
 for c in list(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Paint no replacement pixels. Every brow hair is a curved, tapered physical object
# sampled directly on the actual evaluated face surface with a ray intersection.
# The three-dimensional brows use a gently arched design and uneven natural roots.
mats=[]
for i,rgba in enumerate([(0.029,.012,.014,1),(.041,.018,.018,1),(.060,.026,.023,1),(.020,.008,.01,1),(.079,.036,.030,1)]):
 m=bpy.data.materials.new('V231 pigmented keratin fiber %d'%i);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba;p.inputs['Roughness'].default_value=.46;p.inputs['Specular IOR Level'].default_value=.28;mats.append(m)
rng=random.Random(2302027);counts=[];all_roots=[]
def surface(x,z):
 loc,n,ind,dist=bvh.ray_cast(Vector((x,-.25,z)),Vector((0,1,0)),.29)
 if loc is None or not -.16<loc.y<-.045:return None
 return loc,n
for side in [-1,1]:
 cur=bpy.data.curves.new('V231 anatomical tapered brow splines '+str(side),'CURVE');cur.dimensions='3D';cur.resolution_u=1;cur.bevel_depth=.000041;cur.bevel_resolution=2
 for m in mats:cur.materials.append(m)
 accepted=0
 for ii in range(1900):
  u=rng.uniform(0,1)
  # taper density at both ends, strongest over inner middle segment
  if rng.random()>min(1.,.43+2.8*u,4.7*(1-u)+.10):continue
  x=.0185+.0438*u
  z=.1762+.0036*math.sin(math.pi*u)**.8-.0018*u
  # follow physiological asymmetric face without mirroring the mesh itself
  z+=.0007 if side>0 else -.00025
  thickness=.0012+.0027*(math.sin(math.pi*(u+.045)/1.12)**.8 if u<.92 else .20)
  z+=rng.gauss(0,.30*thickness)
  x+=rng.uniform(-.00065,.00065)
  root=surface(side*x,z)
  if root is None:continue
  length=rng.uniform(.0026,.0056)*(1.-.28*u)
  dx=length*(.30+.66*u);dz=length*(.78*(1-u)-.21*u)
  pts=[]
  for j in range(7):
   t=j/6
   xx=side*(x+dx*t);zz=z+dz*t+.00050*math.sin(math.pi*t)
   hit=surface(xx,zz)
   if hit is None:break
   loc,n=hit
   lift=.000080+.00018*math.sin(math.pi*t)+.00005*t
   # use ray direction offset rather than arbitrary plane to follow brow ridge.
   loc.y-=lift;pts.append(loc)
  if len(pts)!=7:continue
  sp=cur.splines.new('POLY');sp.points.add(6);sp.material_index=rng.choices(range(5),[35,32,12,16,5])[0]
  rad=rng.uniform(.75,1.20)
  for j,(p,co) in enumerate(zip(sp.points,pts)):
   p.co=(*co,1);p.radius=rad*(.98-.86*(j/6)**1.3)
  all_roots.append(tuple(pts[0]));accepted+=1
 ob=bpy.data.objects.new('V231 independent individual rooted anatomical brow '+('R' if side>0 else 'L'),cur);target.objects.link(ob);counts.append(accepted)
assert min(counts)>400,counts
hashes={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images};assert len(hashes)==5
info={'parent':'V229','purpose':'replace rigid polygon brow and overlapping older fiber layers with surface-conforming tapered hair fibers','old_objects_archived_not_deleted':[o.name for o in old],'new_actual_individual_brow_splines':counts,'actual_vertices_of_face_unchanged':True,'true_surface_ray_conforming':True,'root_world_bounds':[[min(p[i] for p in all_roots),max(p[i] for p in all_roots)]for i in range(3)],'packed_original_texture_hashes':hashes,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v231.blend'),compress=True)
(R/'brow-groom-study-v231.json').write_text(json.dumps(info,indent=2));print(info)
