import bpy,math,random,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v22.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];deg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(deg);me=ev.to_mesh()
bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
C=Vector((0,-.012,.195))
def direction(a,t):return Vector((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)))
def theta_limit(a):return .94+1.02*(math.sin(a)+1)/2+.055*math.sin(2*a+.35)
def mod_limit(a):
 front=max(0,-math.sin(a))**2
 # Asymmetric side part: one temple covered, high swept opening on its opposite side.
 return theta_limit(a)+front*(.19-.42*math.cos(a)-.075*math.exp(-((math.cos(a)-.43)/.30)**2))
def scalp(a,t,offset):
 d=direction(a,t);p,n,k,dist=bt.ray_cast(C,d)
 return None if p is None else p+d*offset
def warp(p):
 d=(Vector(p)-C);r=d.length;d.normalize();a=math.atan2(d.y,d.x);t=math.acos(max(-1,min(1,d.z)));lim=theta_limit(a);q=t/max(.01,lim)
 change=(mod_limit(a)-lim)*min(1,q)**1.8
 if abs(change)<1e-5:return Vector(p)
 surf,n,k,dist=bt.ray_cast(C,d)
 if surf is None:return Vector(p)
 offset=max(.001,min(.018,r-dist))
 new=scalp(a,t+change,offset)
 return Vector(p) if new is None else new
cap=next(o for o in s.objects if o.name.startswith('V17 true fitted continuous'))
nav=0
for v in cap.data.vertices:
 p=warp(v.co)
 if (p-v.co).length>.0001:nav+=1
 v.co=p
fib=0
for o in s.objects:
 if o.type=='CURVE' and o.name.startswith('V17 scalp-bound separate brush flow'):
  for sp in o.data.splines:
   for v in sp.points:
    p=warp(Vector(v.co[:3]));v.co=(*p,1)
   fib+=1
# Thin the very large foreground continuous core that hides individual strand flow. Preserve all original guide fibers.
cores=[]
for o in s.objects:
 if o.type=='MESH' and o.name.startswith(('V22 independently swept asymmetric wave','V17 separated swept forehead lock')):
  if 'volume' not in o.name:continue
  K=16;V=o.data.vertices
  if len(V)%K:continue
  for j in range(len(V)//K):
   c=sum((V[j*K+i].co for i in range(K)),Vector())/K
   for i in range(K):
    v=V[j*K+i];v.co=c+(v.co-c)*.70
  cores.append(o.name)
# Add real hair-root filaments over frontal cap: individual paths along actual skull, start at variable hairline.
col=bpy.data.collections.new('V23 front tapered flowing rooted hair');s.collection.children.link(col)
mats=[m for m in bpy.data.materials if m.name.startswith('V17 wine-brown filament')];random.seed(2307)
n=0
for k in range(12):
 cu=bpy.data.curves.new('V23 contoured swept root filaments %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000038;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for i in range(180):
  a0=-math.pi+math.pi*(k+random.random())/12
  t0=mod_limit(a0)-random.uniform(.0005,.075)
  # Visibly swept radial lines, traveling toward high asymmetric part and then back.
  path=[];off=random.uniform(.0043,.0072);phase=random.uniform(0,math.tau)
  d0=direction(a0,t0);d1=direction(-.22,.35)
  for j in range(34):
   t=j/33;d=(d0*(1-t)+d1*t).normalized();a=math.atan2(d.y,d.x);th=math.acos(max(-1,min(1,d.z)))
   p=scalp(a,th,off+.0025*math.sin(math.pi*t)+.00025*math.sin(phase+math.tau*t))
   if p is not None:path.append(p)
  if len(path)<6:continue
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=random.choices(range(len(mats)),[2,3,2,2,.3,1])[0]
  for j,(v,p) in enumerate(zip(sp.points,path)):v.co=(*p,1);v.radius=max(.08,.9-.7*(j/(len(path)-1))**3)
  n+=1
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# Break mat cap specularity with fine directional procedural hair texture, no external maps.
ma=cap.data.materials[0];nt=ma.node_tree;b=nt.nodes.get('Principled BSDF')
b.inputs['Roughness'].default_value=.49;b.inputs['Anisotropic'].default_value=.65;b.inputs['Specular IOR Level'].default_value=.26
# Add distinct auburn edge glints on physical independent fibers, no uniform red overlay.
for j,m in enumerate(mats):
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Anisotropic'].default_value=.75;q.inputs['Roughness'].default_value=.34+(j%3)*.035
 q.inputs['Specular IOR Level'].default_value=.42
# Keep same exact camera and lighting for a truthful V22 vs V23 comparison.
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath=str(R/'v23-portrait.png');s.cycles.samples=40
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v23.blend'),compress=True)
(R/'hairline-study-v23.json').write_text(json.dumps({'cap_vertex_changes':nav,'existing_scalp_fibers_reprojected':fib,'new_rooted_paths':n,'foreground_cores_thinned':len(cores),'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
