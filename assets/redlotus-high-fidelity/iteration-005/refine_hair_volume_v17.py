import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v16.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
# Rebuild the visible hair volumes, preserve all old card and curve geometry hidden for rollback/LOD.
old_prefixes=('Auburn ponytail hair cards','V7 real long wavy lock','V8 independently curved side lock','V7 rear card following','V13 fine brushback crown tress','R side scalp individual fibers','L side scalp individual fibers','Individual swept crown lock','Loose asymmetric temple tress','Scalp-following left sweep','Scalp-following right swept','L fine rear crown fibers V5','R fine rear crown fibers V5','L swept rear crown fine fibers','R swept rear crown fine fibers','Separate dark crown tie wrap')
hidden=0
for o in s.objects:
 if o.name.startswith(old_prefixes):o.hide_render=True;o.hide_viewport=True;hidden+=1
col=bpy.data.collections.new('V17 sculpted anatomical hair cap, separated wavy volumes and real fine fibers');s.collection.children.link(col)
random.seed(1182)
def mat(n,c,r=.40,anis=.6):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=anis;b.inputs['Specular IOR Level'].default_value=.36;return m
mats=[mat('V17 wine-brown filament '+str(i),c,r) for i,(c,r) in enumerate([((.014,.003,.006),.40),((.022,.005,.011),.39),((.036,.009,.020),.40),((.049,.013,.027),.43),((.071,.02,.038),.40),((.018,.004,.010),.42)])]
base=mat('V17 natural dark auburn hair volume core',(.016,.004,.009),.46,.45)
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh()
bt=BVHTree.FromPolygons([ev.matrix_world@p.co for p in me.vertices],[tuple(q.vertices) for q in me.polygons]);ev.to_mesh_clear()
C=Vector((0,-.012,.195))
def direction(az,theta):return Vector((math.cos(az)*math.sin(theta),math.sin(az)*math.sin(theta),math.cos(theta)))
def limit(a):
 # front (-Y) exposes forehead, sides just above auditory pads, rear reaches nape.
 u=(math.sin(a)+1)/2
 return .94+1.02*u+.055*math.sin(2*a+.35)
def scalp(d,offset=.004):
 d=d.normalized();p,n,i,t=bt.ray_cast(C,d)
 if p is None or t<.025:return None
 return p+d*offset
def mesh(n,V,F,m):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
# Continuous cap, fitted to actual organic head vertex geometry; no scalp photographs, no texture projection.
V=[];F=[];N=120;J=28
for j in range(J):
 f=.022+.978*j/(J-1)
 for i in range(N):
  a=math.tau*i/N;t=limit(a)*f;p=scalp(direction(a,t),.0036)
  if p is None:raise RuntimeError('head scalp surface unavailable')
  V.append(p)
for j in range(J-1):
 for i in range(N):a=j*N+i;b=j*N+(i+1)%N;F.append([a,b,b+N,a+N])
F.append(list(range(N-1,-1,-1)))
o=mesh('V17 true fitted continuous hair base cap',V,F,base);so=o.modifiers.new('thin actual fitted cap','SOLIDIFY');so.thickness=.0014;so.offset=-1
# Individual physical fibers following actual scalp from hairline to high gathered ponytail root.
def make_hairs(n,paths,r=.000033):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 count=0
 for path in paths:
  if len(path)<6:continue
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=random.choices(range(len(mats)),weights=[2,3,3,1.5,.5,2])[0];count+=1
  for j,(v,p) in enumerate(zip(sp.points,path)):v.co=(*p,1);v.radius=max(.08,1-.76*(j/(len(path)-1))**2)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);return count
root_dir=direction(math.pi/2,.86)
count=0
for k in range(24):
 paths=[]
 for i in range(190):
  a=math.tau*(k+random.random())/24;t0=limit(a)-random.uniform(.001,.055);d0=direction(a,t0);off=random.uniform(.0042,.0068);path=[]
  # great-circle interpolation via normalized linear blend, slightly twist in side part, actual BVH projection.
  # short fibers remain coherent and attached, not a single rigid sheet.
  for j in range(36):
   t=j/35;d=(d0*(1-t)+root_dir*t).normalized();d.x+=.065*math.sin(math.pi*t)*math.cos(a);d.normalize()
   p=scalp(d,off+.0015*math.sin(math.pi*t))
   if p is not None:path.append(p)
  paths.append(path)
 count+=make_hairs('V17 scalp-bound separate brush flow %02d'%k,paths,.000027)
# Smooth curved guide utility with true cross-sectional hair clump mesh and fine strand population.
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(g,n=9):
 g=list(map(Vector,g));a=[]
 for j in range(len(g)-1):
  for i in range(n):a.append(cat(g[max(0,j-1)],g[j],g[j+1],g[min(len(g)-1,j+2)],i/n))
 return a+[g[-1]]
def frames(P):
 Q=[]
 for i,p in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized();ref=Vector((0,0,1)) if abs(t.z)<.85 else Vector((0,1,0))
  a=t.cross(ref).normalized();b=t.cross(a).normalized();Q.append((a,b))
 return Q
def lock(name,g,width,thick,fibers,base_color=None):
 P=sample(g,10);F=frames(P);N=len(P);K=16;V=[];Q=[]
 for i,(p,(a,b)) in enumerate(zip(P,F)):
  t=i/(N-1);fac=(.25+.75*math.sin(math.pi*t)**.57)*(1-.82*t**3)
  if i==N-1:fac=.075
  for k in range(K):
   ang=math.tau*k/K;V.append(p+a*(width*fac*math.cos(ang))+b*(thick*fac*math.sin(ang)))
 for i in range(N-1):
  for k in range(K):q=i*K+k;r=i*K+(k+1)%K;Q.append([q,r,r+K,q+K])
 Q+=[list(range(K-1,-1,-1)),[(N-1)*K+k for k in range(K)]]
 mesh(name+' coherent curved volume',V,Q,base_color or base)
 paths=[]
 for i in range(fibers):
  # A somewhat loose phase distribution produces visible individual glossy strands following the same wavy lock.
  a0=math.tau*(i/fibers)+random.uniform(-.018,.018);phase=random.uniform(-.18,.18);rad=random.uniform(.92,1.19);path=[]
  for j,(p,(a,b)) in enumerate(zip(P,F)):
   t=j/(N-1);fac=(.25+.75*math.sin(math.pi*t)**.57)*(1-.82*t**3)
   if j==N-1:fac=.08
   ang=a0+.55*math.sin(2*math.pi*t+phase)+.12*t
   q=p+a*(width*fac*rad*math.cos(ang))+b*(thick*fac*rad*math.sin(ang));path.append(q)
  paths.append(path)
 return make_hairs(name+' real filament overlay',paths,.000032)
# high gathered hair in rear: coherent discrete wavy sculpted volumes (not a homogeneous brush).
# Exposed outer surface placed close to the actual head, ends terminate above cyan spine core.
# Start root from actual rear scalp near C+direction(pi/2,.86), then art-directed natural, distinct asymmetric waves.
root=scalp(root_dir,.0056);root=Vector((0,.086,.257)) if root is None else root
tail_count=0
for k in range(11):
 center=(k-5)*.0085;sg=-1 if k<5 else 1;phase=.82*k
 length=[.352,.365,.373,.345,.365,.376,.338,.358,.365,.333,.35][k]
 pts=[]
 for j in range(8):
  t=j/7;w=math.sin(math.pi*t)**.73;x=root.x+center*(.25+.75*w)+.015*math.sin(math.tau*1.27*t+phase)*w
  y=root.y+.052*math.sin(math.pi*.84*t)+.008*math.sin(math.tau*1.55*t+phase)*w+.006*(k%3)*w
  z=root.z-length*t
  pts.append((x,y,z))
 tail_count+=lock('V17 separately sculpted long wavy ponytail lock %02d'%k,pts,.0095+.0015*(k%3),.0053+.0008*(k%2),260)
# Distinct side swept forelocks: curves with volume following original hair part, softly offset from face and tapering around temples.
guides=[
[(.030,-.055,.276),(.014,-.078,.282),(-.013,-.097,.270),(-.047,-.111,.242),(-.063,-.100,.211),(-.068,-.083,.184),(-.062,-.080,.164)],
[(.026,-.042,.283),(.001,-.072,.286),(-.032,-.095,.275),(-.054,-.106,.246),(-.070,-.093,.213),(-.074,-.079,.190)],
[(.039,-.054,.275),(.052,-.075,.263),(.064,-.078,.242),(.069,-.070,.208),(.063,-.064,.178)],
[(-.018,-.091,.260),(-.038,-.113,.251),(-.052,-.117,.225),(-.057,-.111,.199),(-.065,-.097,.174),(-.053,-.084,.146)]
]
fore_count=0
for i,g in enumerate(guides):fore_count+=lock('V17 separated swept forehead lock %02d'%i,g,[.012,.010,.008,.005][i],[.0038,.0036,.0028,.0023][i],420)
# Delicate cheek-side flyaway groups curl beside the face without occluding eyes, like reference side strands.
fly=0
for sg,tag in [(-1,'L'),(1,'R')]:
 for k in range(3):
  g=[(sg*.061,-.067,.240),(sg*.071,-.083,.214),(sg*.064,-.105,.180),(sg*.069,-.098,.156),(sg*.059,-.086,.127+.012*k)]
  P=sample(g,8);paths=[]
  for i in range(45):
   shift=Vector((random.uniform(-.0022,.0022),random.uniform(-.0015,.0015),random.uniform(-.001,.001)));paths.append([q+shift*math.sin(math.pi*j/(len(P)-1)) for j,q in enumerate(P)])
  fly+=make_hairs(tag+' separate delicate curved loose flyaway '+str(k),paths,.000025)
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=44;s.render.resolution_x=1050;s.render.resolution_y=1500;s.render.filepath='//v17-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v17.blend'),compress=True)
(R/'hair-volume-study-v17.json').write_text(json.dumps({'hidden_old_hair_objects_preserved':hidden,'scalp_bound_individual_fibers':count,'separate_wavy_tail_volumes':11,'tail_individual_fibers':tail_count,'forehead_lock_volumes':4,'forehead_fibers':fore_count,'loose_flyaways':fly,'original_geometry_not_photo_projection':True,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('back',(0,3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('front',(0,-3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v17-'+name+'.png'));bpy.ops.render.render(write_still=True)
