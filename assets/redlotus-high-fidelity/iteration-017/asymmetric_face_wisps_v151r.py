import bpy,math,random,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v150b.blend'));s=bpy.context.scene;hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];body=s.objects['Continuous organic body and flexible suit']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
T=tree(body);random.seed(150)
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
old=[o for o in hair.objects if not o.hide_render and 'V78R' in o.name and ('individual tapered loose side hair lock' in o.name or 'genuine loose side strand group' in o.name)]
assert len(old)==12
for o in old:
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.71;b.inputs['Specular IOR Level'].default_value=.38;return m
base=mat('V151 red-brown asymmetric front loose hair volume',(.027,.0065,.012),.43)
mats=[mat('V151 subtle burgundy natural loose strand '+str(i),c,r) for i,(c,r) in enumerate([((.023,.005,.009),.43),((.037,.008,.014),.38),((.058,.014,.025),.37),((.078,.022,.040),.39)])]
def cat(a,b,c,d,t):return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(G,N=17):
 G=list(map(Vector,G));return [cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],j/N) for i in range(len(G)-1) for j in range(N)]+[G[-1]]
guides=[
 ('L',0,[(-.078,-.068,.234),(-.084,-.079,.203),(-.087,-.086,.173),(-.081,-.091,.152),(-.074,-.088,.128),(-.079,-.081,.102),(-.088,-.061,.072)],.0025,.0014),
 ('L',1,[(-.084,-.064,.224),(-.094,-.077,.192),(-.099,-.087,.155),(-.096,-.090,.124),(-.088,-.081,.093),(-.094,-.061,.071),(-.102,-.045,.054)],.0018,.0010),
 ('R',0,[(.078,-.061,.224),(.088,-.075,.194),(.095,-.083,.159),(.085,-.081,.137),(.089,-.066,.105),(.100,-.045,.078)],.0020,.0011)
]
stats=[]
for side,k,G,width,depth in guides:
 P=sample(G);nclear=0
 for p in P:
  if .056<p.z<.23:
   q,n,idx,d=T.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)))
   if q is not None and p.y>q.y-.0034:p.y=q.y-.0034;nclear+=1
 frames=[]
 for j,p in enumerate(P):
  tangent=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized();a=tangent.cross(Vector((0,1,0))).normalized();b=tangent.cross(a).normalized();frames.append((a,b))
 N=len(P);K=16;V=[];F=[]
 def taper(t):return (.24+.76*math.sin(math.pi*t)**.62)*(1-.93*t**3)
 for i,(p,(a,b)) in enumerate(zip(P,frames)):
  t=i/(N-1);f=taper(t)
  for j in range(K):
   ang=math.tau*j/K;V.append(p+a*(width*f*math.cos(ang))+b*(depth*f*math.sin(ang)))
 for i in range(N-1):
  for j in range(K):a=i*K+j;b=i*K+(j+1)%K;F.append((a,b,b+K,a+K))
 F.extend([tuple(range(K-1,-1,-1)),tuple((N-1)*K+j for j in range(K))])
 name=f'{side} V151 asymmetric sculpted temple loose lock {k}';me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);hair.objects.link(ob);me.materials.append(base)
 for f in me.polygons:f.use_smooth=True
 cu=bpy.data.curves.new(f'{side} V151 real independent loose hair fibers {k}','CURVE');cu.dimensions='3D';cu.bevel_depth=.000028;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for j in range(95):
  phi=math.tau*j/95+random.uniform(-.04,.04);rr=random.uniform(.94,1.12);sp=cu.splines.new('POLY');sp.points.add(N-1);sp.material_index=random.choices(range(4),[3,4,2,1])[0]
  for i,(v,(p,(a,b))) in enumerate(zip(sp.points,zip(P,frames))):
   t=i/(N-1);f=taper(t);q=p+a*(width*f*rr*math.cos(phi+.25*t))+b*(depth*f*rr*math.sin(phi+.25*t));v.co=(*q,1);v.radius=max(.07,1-.89*t**4)
 ob=bpy.data.objects.new(cu.name,cu);hair.objects.link(ob);stats.append({'side':side,'actual_mesh_vertices':len(V),'actual_fibers':95,'actual_centerline_points_corrected_for_face':nclear})
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v151-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v151.blend'),compress=True)
(R/'asymmetric-wisp-study-v151.json').write_text(json.dumps({'actual_independent_locks':stats,'archived_earlier_long_wisps':len(old),'draft_not_accepted':True},indent=2))
