import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v24.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections.new('V25 layered high ponytail, rear sleeves and visual textile detail');s.collection.children.link(col)
random.seed(2505)
# Avoid crossing upper decorative tailoring lines where V24 meets the older waist seam.
for o in s.objects:
 if o.name.endswith('fitted anatomical seam silver thread 2'):o.hide_render=True;o.hide_viewport=True
def mat(n,c,r=.40,anis=.6):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=anis;b.inputs['Specular IOR Level'].default_value=.40;return m
mats=[mat('V25 wine luminous fine hair strand '+str(i),c,r) for i,(c,r) in enumerate([((.022,.004,.009),.37),((.036,.007,.015),.35),((.054,.011,.023),.36),((.076,.019,.036),.34),((.108,.030,.054),.35),((.019,.004,.009),.39)])]
base=mat('V25 long wine locks inner shadow',(.022,.005,.010),.47,.58)
def mesh(n,V,F,m):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def make_hairs(n,paths,r=.000033):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 count=0
 for path in paths:
  if len(path)<6:continue
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=random.choices(range(len(mats)),weights=[2,3,3,2,.45,2])[0];count+=1
  for j,(v,p) in enumerate(zip(sp.points,path)):v.co=(*p,1);v.radius=max(.06,1-.86*(j/(len(path)-1))**2)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);return count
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
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
def back(x,z):
 p,n,k,d=bt.ray_cast(Vector((x,1,z)),Vector((0,-1,0)));return p.y if p is not None else .04
# High tied root visually separates ponytail from cap, new locks widen then separate before their independently tapered ends.
# Depth follows measured posterior anatomy and lies outside the spine ornament rather than passing through it.
count=0;glist=[]
for k in range(14):
 offset=(k-6.5)/6.5;phase=1.11*k;length=.414+.026*math.sin(phase)+.019*(k%3)/2
 root=Vector((offset*.012,.071+.004*(k%4),.282+.002*math.sin(k)))
 P=[]
 for j in range(10):
  t=j/9
  amp=math.sin(math.pi*t)**.72
  x=root.x+offset*.045*amp+.020*math.sin(math.tau*1.10*t+phase)*amp+.010*math.sin(math.tau*2.0*t+phase*.7)*t
  y=root.y+.053*math.sin(math.pi*.80*t)+.012*math.sin(math.tau*1.25*t+phase)*amp+.008*(k%4)*amp
  z=root.z-length*t
  if z<.16:y=max(y,back(x,z)+(.020 if z>-.020 else .037))
  P.append((float(x),float(y),float(z)))
 glist.append(P)
 count+=lock('V25 high gathered individually tapering wavy lock %02d'%k,P,.0065+.0015*(k%3),.0031+.0007*(k%3),280)
# Add fine flyaway locks with visibly different phases. Not a texture or fake 2D layer.
for k,g in enumerate(glist):
 P=sample(g,10);paths=[]
 for i in range(100):
  off=Vector((random.uniform(-.006,.006),random.uniform(-.004,.004),random.uniform(-.003,.003)));phase=random.uniform(0,math.tau)
  path=[]
  for j,p in enumerate(P):
   t=j/(len(P)-1);w=math.sin(math.pi*t);q=p+off*(.22+.85*w)+Vector((.002*math.sin(t*math.tau*1.8+phase)*w,.0015*math.cos(t*math.tau*1.35+phase)*w,0));path.append(q)
  paths.append(path)
 count+=make_hairs('V25 loose long individual strand wave %02d'%k,paths,.000034)
# Darker existing old tail core remains but its front-facing dense clump surfaces are reduced, allowing layered silhouette.
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('V17 separately sculpted long wavy ponytail lock') and len(o.data.vertices)%16==0:
  V=o.data.vertices
  for j in range(len(V)//16):
   c=sum((V[j*16+i].co for i in range(16)),Vector())/16
   for i in range(16):
    v=V[j*16+i];v.co=c+(v.co-c)*.84
# Rear sleeves in reference are deep red with dark narrow flexibility seam, not black entire sleeve.
a=body.data.color_attributes['CostumeColor'];ncolor=0;folds=0
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if .168<X<.30 and -.55<z<-.12 and y>-.055:
  w=smooth((X-.168)/.045)*smooth((y+.055)/.06)*smooth((z+.55)/.025)*smooth((-.12-z)/.034)
  # maintain a dark inner seam and subtle sleeve tonal variation; reference jacket is scarlet.
  seam=.2+.8*smooth((X-.194)/.036)
  q=Vector((.31,.011,.020))*seam+Vector((.024,.026,.032))*(1-seam)
  c=Vector(a.data[v.index].color[:3]);a.data[v.index].color=(*(c.lerp(q,w)),1);ncolor+=1
  # Millimetre-scale bunched elbow fabric surface along exposed rear sleeve, not armor deformation.
  region=math.exp(-((z+.350)/.066)**2)*smooth((X-.19)/.045)*smooth((y+.02)/.054)
  dy=.0016*region*(.75*math.sin((z+.37)*220+14*X)+.25*math.sin((z+.34)*381+9*X))
  if abs(dy)>.00007:v.co.y+=dy;folds+=1
# Flexible-suit surface grain, elongated microscale material detail; previous genuine UV retained. Dark/resin/metal unchanged.
m=body.data.materials[0];nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
old=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None
tc=nt.nodes.new('ShaderNodeTexCoord');vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(620,1020,2800);nt.links.new(tc.outputs['Object'],vec.inputs[0])
noi=nt.nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=1.0;noi.inputs['Detail'].default_value=2.0;nt.links.new(vec.outputs[0],noi.inputs['Vector'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.00018;nt.links.new(noi.outputs['Fac'],bump.inputs['Height'])
if old:nt.links.new(old,bump.inputs['Normal'])
nt.links.new(bump.outputs[0],b.inputs['Normal'])
# Actual separate rear hair and flexible costume surface geometry. All previous ornaments and CC0 packed maps preserved.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
cam=s.camera;cam.location=(0,3.7,-.54);cam.rotation_euler=(Vector((0,0,-.54))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath=str(R/'v25-back.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v25.blend'),compress=True)
(R/'back-study-v25.json').write_text(json.dumps({'new_high_tail_cores':14,'new_individual_hair_paths':count,'rear_sleeve_color_updates':ncolor,'elbow_wrinkle_vertices':folds,'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
