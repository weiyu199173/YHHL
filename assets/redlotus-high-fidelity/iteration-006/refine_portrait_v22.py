import bpy, math, random, json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v21.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V22 portrait layered asymmetrical fine waves');s.collection.children.link(col)
random.seed(1722)
mats=[m for m in bpy.data.materials if m.name.startswith('V17 wine-brown filament')];base=bpy.data.materials.get('V17 natural dark auburn hair volume core')
assert base and len(mats)==6
# Use only existing authored geometry and original independent, hand-directed curves. Interior dark color stays; no reference texture.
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
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=random.choices(range(len(mats)),weights=[2,3,3,1.5,.5,2])[0];count+=1
  for j,(v,p) in enumerate(zip(sp.points,path)):v.co=(*p,1);v.radius=max(.08,1-.76*(j/(len(path)-1))**2)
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
# Swept lock layers should start near the true part and flow to the left side, rather than a straight headband.
guides=[
[(.041,-.046,.279),(.031,-.076,.288),(.007,-.106,.280),(-.027,-.121,.262),(-.051,-.121,.235),(-.066,-.109,.203),(-.074,-.091,.171),(-.062,-.088,.143)],
[(.035,-.046,.284),(.016,-.077,.295),(-.012,-.103,.285),(-.044,-.119,.258),(-.066,-.111,.227),(-.074,-.095,.190),(-.067,-.092,.158)],
[(.047,-.045,.273),(.047,-.076,.270),(.057,-.089,.249),(.067,-.086,.214),(.071,-.077,.183),(.058,-.092,.148)],
[(.018,-.082,.287),(-.006,-.108,.276),(-.032,-.125,.254),(-.050,-.127,.222),(-.057,-.118,.185),(-.050,-.113,.160),(-.040,-.109,.135)]
]
count=0
for k,g in enumerate(guides):count+=lock('V22 independently swept asymmetric wave %02d'%k,g,[.0085,.0073,.0057,.0041][k],[.004,.0033,.0025,.0021][k],460)
# Fine, loosely separated flowing accent strands at varying slight offsets, rather than large rigid sheets.
for k,g in enumerate(guides):
 P=sample(g,10);paths=[]
 for i in range(180):
  off=Vector((random.uniform(-.007,.007),random.uniform(-.003,.003),random.uniform(-.004,.004)));phase=random.uniform(0,math.tau)
  paths.append([p+off*(.25+.75*math.sin(math.pi*j/(len(P)-1)))+Vector((.0018*math.sin(phase+j*.19),-.0008,.0011*math.cos(phase+j*.16))) for j,p in enumerate(P)])
 count+=make_hairs('V22 flowing finer asymmetric individual hairs %02d'%k,paths,.000032)
# Adjust authored masks only (not image projection): stronger smoky wine eyelids and subtle cheek warmth.
attr=body.data.color_attributes['MakeupMasksV11'];n=0
for v in body.data.vertices:
 c=attr.data[v.index].color
 if max(c[:3])<.0001:continue
 c[0]=min(.78,c[0]*1.29);c[1]=min(1,c[1]*1.04);c[2]=min(.99,c[2]*1.26);n+=1
nt=body.data.materials[1].node_tree
for node in nt.nodes:
 if node.type=='MIX_RGB' and node.blend_type=='MIX':
  a=node.inputs[2].default_value
  if abs(a[0]-.40)<.03:node.inputs[2].default_value=(.32,.055,.070,1)
  elif abs(a[0]-.095)<.025:node.inputs[2].default_value=(.061,.020,.036,1)
  elif abs(a[0]-.155)<.025:node.inputs[2].default_value=(.115,.018,.028,1)
# Existing original eye, brows, scalp, wiring and all torso components preserved.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
cam=s.camera;cam.location=(.065,-.96,.197);cam.rotation_euler=(Vector((0,-.025,.132))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6
s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.cycles.use_denoising=False
for o in s.objects:
 if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.89;o.location.x-=.30
 if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.72
s.render.filepath=str(R/'v22-portrait.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v22.blend'),compress=True)
(R/'portrait-study-v22.json').write_text(json.dumps({'new_individual_hair_paths':count,'new_independent_swept_volumes':len(guides),'authored_face_color_mask_points_updated':n,'experimental_unaccepted':True},indent=2))
bpy.ops.render.render(write_still=True)
