import bpy,math,random,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v77r.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];body=s.objects['Continuous organic body and flexible suit'];random.seed(7878)
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
bt=tree(body)
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.74;b.inputs['Specular IOR Level'].default_value=.36;return m
base=mat('V78R sculpted dark red-brown loose side hair volume',(.024,.006,.011),.43)
mats=[mat('V78R varied loose auburn fine hair '+str(i),c,r) for i,(c,r) in enumerate([((.022,.005,.009),.40),((.036,.008,.014),.37),((.054,.013,.023),.35),((.078,.025,.041),.36),((.018,.004,.008),.44)])]
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(G,n=13):
 G=list(map(Vector,G));return [cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],j/n) for i in range(len(G)-1) for j in range(n)]+[G[-1]]
def frames(P):
 A=[]
 for i,p in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized();a=t.cross(Vector((0,1,0))).normalized();b=t.cross(a).normalized();A.append((a,b))
 return A
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 guides=[
 [(sg*.061,-.066,.232),(sg*.070,-.090,.202),(sg*.076,-.103,.167),(sg*.069,-.110,.139),(sg*.067,-.106,.113),(sg*.080,-.084,.086),(sg*.074,-.083,.057),(sg*.087,-.056,.033)],
 [(sg*.067,-.055,.214),(sg*.080,-.085,.183),(sg*.084,-.095,.153),(sg*.075,-.104,.128),(sg*.084,-.094,.095),(sg*.097,-.063,.065),(sg*.088,-.073,.040),(sg*.105,-.039,.003)],
 [(sg*.072,-.051,.204),(sg*.087,-.074,.171),(sg*.095,-.078,.137),(sg*.089,-.092,.104),(sg*.103,-.067,.067),(sg*.100,-.060,.037),(sg*.115,-.033,.001)]
 ]
 nlocks=0;nfibers=0;clear=0
 for k,G in enumerate(guides):
  if sg<0 and k==2:G[-1]=(sg*.116,-.039,-.022)
  P=sample(G)
  # Conform any near cheek centerline to actual face silhouette: keep thin shafts in front, but away from face.
  for j,p in enumerate(P):
   if .065<p.z<.22:
    q,n,idx,d=bt.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)))
    if q is not None and p.y>q.y-.0045:p.y=q.y-.0045;clear+=1
  A=frames(P);N=len(P);K=14;V=[];F=[];width=[.00255,.00220,.00165][k];depth=[.00125,.00115,.00085][k]
  for i,(p,(a,b)) in enumerate(zip(P,A)):
   t=i/(N-1);en=(.30+.70*math.sin(math.pi*t)**.6)*(1-.91*t**4)
   for j in range(K):
    u=math.tau*j/K;V.append(p+a*(width*en*math.cos(u))+b*(depth*en*math.sin(u)))
  for i in range(N-1):
   for j in range(K):a=i*K+j;b=i*K+(j+1)%K;F.append((a,b,b+K,a+K))
  F.extend([tuple(range(K-1,-1,-1)),tuple((N-1)*K+j for j in range(K))])
  me=bpy.data.meshes.new(tag+' V78R individual tapered loose side hair lock '+str(k));me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(base)
  for f in me.polygons:f.use_smooth=True
  cu=bpy.data.curves.new(tag+' V78R genuine loose side strand group '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000031;cu.bevel_resolution=1
  for m in mats:cu.materials.append(m)
  for i in range(175):
   phi=math.tau*i/175+random.uniform(-.04,.04);rad=random.uniform(.84,1.40);sp=cu.splines.new('POLY');sp.points.add(N-1);sp.material_index=random.choices(range(5),[4,3,2,1,3])[0]
   for j,(v,(p,(a,b))) in enumerate(zip(sp.points,zip(P,A))):
    t=j/(N-1);f=(.30+.70*math.sin(math.pi*t)**.6)*(1-.91*t**4);q=p+a*(width*f*rad*math.cos(phi+.6*t))+b*(depth*f*rad*math.sin(phi+.6*t));q.x+=.00065*math.sin(phi+math.tau*t)*math.sin(math.pi*t);v.co=(*q,1);v.radius=max(.06,.96*(1-.88*t**4))
   nfibers+=1
  ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);nlocks+=1
 stats[tag]={'real_individual_wavy_lock_meshes':nlocks,'actual_fiber_paths':nfibers,'centerline_points_corrected_to_face_clearance':clear}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v78r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v78r.blend'),compress=True)
(R/'side-locks-study-v78r.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=900;s.render.resolution_y=1080;s.cycles.samples=30;s.render.filepath=str(R/'v78r-portrait.png');bpy.ops.render.render(write_still=True)
