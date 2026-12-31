import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v17.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V18 longer layered fine hair waves and natural nape locks');s.collection.children.link(col)
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@p.co for p in me.vertices],[tuple(q.vertices) for q in me.polygons]);ev.to_mesh_clear()
random.seed(618);mats=[m for m in bpy.data.materials if m.name.startswith('V17 wine-brown filament')]
# Each actual V17 lock has a meshed core and a fiber curve object. Lengthen independently and reduce its smooth core width,
# while retaining the individually curved strands. Wave crests and tips remain separate and tapered.
def back_surface(x,z):
 p,n,k,d=bt.ray_cast(Vector((x,1,z)),Vector((0,-1,0)));return p.y if p is not None else .04
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
n=0;added=0
for k in range(11):
 name='V17 separately sculpted long wavy ponytail lock %02d'%k
 core=next((o for o in s.objects if o.name.startswith(name) and o.type=='MESH'),None);fib=next((o for o in s.objects if o.name.startswith(name) and o.type=='CURVE'),None)
 if not core or not fib:continue
 vv=core.data.vertices;K=16;J=len(vv)//K;centers=[]
 for j in range(J):centers.append(sum((vv[j*K+i].co for i in range(K)),Vector())/K)
 root=centers[0].copy();end=centers[-1].copy();ln=max(.1,root.z-end.z)
 factor=1.20+.045*(k%3)
 def warp(p,t):
  q=p.copy();w=math.sin(math.pi*max(0,min(1,t)))**.75
  q.z=root.z+(p.z-root.z)*factor
  # slightly wider and more loose at mid-length; staggered tips reveal cyan core
  q.x=p.x*(1+.17*w)+.011*math.sin(2*math.pi*1.18*t+.67*k)*w
  # keep close to curved back but physically outside silhouette
  q.y=p.y-.006*w
  if q.z<.08:q.y=max(q.y,back_surface(q.x,q.z)+.023)
  return q
 for j in range(J):
  t=j/max(1,J-1);c=centers[j];w=warp(c,t)
  for i in range(K):
   v=vv[j*K+i];v.co=w+(v.co-c)*(.70+.10*(1-t))
 # reduce the solid "sausage" look: individual fibers extend outside the thinner core.
 for sp in fib.data.splines:
  N=len(sp.points)
  for i,p in enumerate(sp.points):
   t=i/max(1,N-1);q=warp(Vector(p.co[:3]),t);p.co=(*q,1);p.radius*=.91
 fib.data.bevel_depth=.000034;n+=1
 # 150 additional separated fine strands per lock for textured outer surface, based on actual existing deformed fibers.
 cu=bpy.data.curves.new('V19 extra individual hair strands %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000028;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for i in range(150):
  sp0=fib.data.splines[(i*7)%len(fib.data.splines)];sp=cu.splines.new('POLY');sp.points.add(len(sp0.points)-1);sp.material_index=random.randrange(len(mats));off=Vector((random.uniform(-.0016,.0016),random.uniform(-.0014,.0014),random.uniform(-.0007,.0007)))
  for j,(a,b) in enumerate(zip(sp0.points,sp.points)):
   t=j/(len(sp0.points)-1);q=Vector(a.co[:3])+off*math.sin(math.pi*t);b.co=(*q,1);b.radius=max(.07,.80-.68*t)
  added+=1
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# thinner forelocks: keep flowing silhouette but no large rigid stylized strips. Fine fibers remain outer layer.
for k in range(4):
 core=s.objects.get('V17 separated swept forehead lock %02d coherent curved volume'%k)
 if not core:continue
 K=16;V=core.data.vertices
 for j in range(len(V)//K):
  c=sum((V[j*K+i].co for i in range(K)),Vector())/K
  for i in range(K):v=V[j*K+i];v.co=c+(v.co-c)*.70
# Natural side/nape loose waves cover visibly bare lower scalp, separate thin flowing curves with fine physical fibers.
counts=0
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(g):
 P=list(map(Vector,g));res=[]
 for j in range(len(P)-1):
  for k in range(10):res.append(cat(P[max(0,j-1)],P[j],P[j+1],P[min(len(P)-1,j+2)],k/10))
 return res+[P[-1]]
for sg,tag in [(-1,'L'),(1,'R')]:
 for k in range(4):
  g=[(sg*(.039+.004*k),.056,.240),(sg*(.066+.003*k),.067,.199),(sg*(.060+.004*k),.080,.144),
     (sg*(.055+.003*k),.068,.080),(sg*(.049+.004*k),.091,.035),(sg*(.043+.003*k),.103,-.029-.007*k)]
  P=sample(g);cu=bpy.data.curves.new(tag+' natural shorter nape wave '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000032;cu.bevel_resolution=1
  for m in mats:cu.materials.append(m)
  for i in range(190):
   off=Vector((random.uniform(-.004,.004),random.uniform(-.0035,.0035),random.uniform(-.002,.002)));sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.material_index=random.randrange(len(mats))
   for j,q in enumerate(P):
    t=j/(len(P)-1);p=q+off*(.20+.80*math.sin(math.pi*t));sp.points[j].co=(*p,1);sp.points[j].radius=max(.07,1-.86*t)
   counts+=1
  o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# Sculpted base scalp gets realistic fine procedural micro-strand sheen, less waxy than the volume.
for m in bpy.data.materials:
 if m.name.startswith('V17 natural dark auburn hair volume core'):
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.50;b.inputs['Specular IOR Level'].default_value=.29
# no private textures; preserve independent hidden previous hair study and full structure.
assert n==11, n
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=44;s.render.resolution_x=1050;s.render.resolution_y=1500;s.render.filepath='//v19-back.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v19.blend'),compress=True)
(R/'hair-soften-study-v19.json').write_text(json.dumps({'existing_lock_cores_thinned_and_lengthened':n,'new_fine_hair_fibers':added,'additional_nape_fibers':counts,'forehead_lock_cores_thinned':4,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('back',(0,3.7,-.54),(0,0,-.54)),('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v19-'+name+'.png'));bpy.ops.render.render(write_still=True)
