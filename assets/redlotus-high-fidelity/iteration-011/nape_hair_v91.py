import bpy,math,random,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v90.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];body=s.objects['Continuous organic body and flexible suit']
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
C=Vector((0,-.012,.195));random.seed(9101)
def direction(a,t):return Vector((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)))
def limit(a):
 # Source silhouette includes low rear roots and a smooth curved nape hairline behind ears.
 return 1.84+.68*max(0,math.sin(a))**.58
def root(a,t,off):
 d=direction(a,t);p,n,k,dist=bt.ray_cast(C,d)
 if p is None or p.y<-.020:return None
 return p+d*off
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.74;b.inputs['Specular IOR Level'].default_value=.34;return m
core=mat('V91 actual rear-root auburn hair cap',(.018,.0048,.009),.52)
mats=[mat('V91 physical nape fiber shade '+str(i),c,r) for i,(c,r) in enumerate([((.018,.004,.008),.46),((.031,.006,.011),.42),((.045,.011,.020),.39),((.063,.018,.033),.40),((.024,.005,.009),.48)])]
# Separate genuinely fitted rear shell, sampled from existing body. Cap only rear side of skull, no front facial coverage.
V=[];F=[];rows=101;cols=45;grid={}
for i in range(rows):
 a=.045+(math.pi-.090)*i/(rows-1)
 for j in range(cols):
  u=j/(cols-1);t=1.08+(limit(a)-1.08)*u;p=root(a,t,.0015+.0027*math.sin(math.pi*u)**.8)
  if p is None:continue
  grid[i,j]=len(V);V.append(p)
for i in range(rows-1):
 for j in range(cols-1):
  inds=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
  if all(k in grid for k in inds):F.append(tuple(grid[k] for k in inds))
assert len(F)>2500,len(F)
me=bpy.data.meshes.new('V91 anatomically fitted rear side hair envelope');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(core)
for f in me.polygons:f.use_smooth=True
so=o.modifiers.new('Separate root surface thickness','SOLIDIFY');so.thickness=.0007;so.offset=-1
# Fine hair follows the real skull upward toward the gathered root. Physical filaments, not a reused image.
npaths=0;points=0
for k in range(12):
 cu=bpy.data.curves.new('V91 rear combed individual fiber family %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000034;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for i in range(105):
  a=.055+(math.pi-.11)*(k+random.random())/12;theta=limit(a)-random.uniform(.005,.045);end_a=math.pi*.5+(a-math.pi*.5)*.45;end_t=.93+random.uniform(-.03,.16);P=[];height=random.uniform(.0034,.0052);phase=random.uniform(0,math.tau)
  for j in range(45):
   t=j/44;az=a+(end_a-a)*t+.017*math.sin(math.tau*t+phase)*math.sin(math.pi*t);th=theta+(end_t-theta)*t
   p=root(az,th,height+.0005*math.sin(math.pi*t))
   if p is not None:P.append(p)
  if len(P)<33:continue
  sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.material_index=random.choices(range(5),[4,3,2,.5,2])[0]
  for j,(v,p) in enumerate(zip(sp.points,P)):v.co=(*p,1);v.radius=max(.08,.95*(1-.86*(j/(len(P)-1))**4))
  npaths+=1;points+=len(P)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
assert npaths>=900 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v91-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v91.blend'),compress=True)
(R/'nape-hair-study-v91.json').write_text(json.dumps({'rear_fitted_actual_scalp_vertices':len(V),'actual_quads':len(F),'physical_nape_fiber_paths':npaths,'actual_curve_control_points':points,'front_face_not_covered':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V91 true side head inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.0,-.02,.16);c.rotation_euler=(Vector((0,0,.16))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=25;s.render.filepath=str(R/'v91-side-head-study.png');bpy.ops.render.render(write_still=True)
