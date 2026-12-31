import bpy,json,math,random,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v66.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];random.seed(6767)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(p):
 x,y,z=p
 if y>-.048 or z<.125 or z>.312:return Vector()
 # Loose forelock drawn out of the inner eye, preserving coherent curl down the left outer cheek.
 tail=smooth((-.017-x)/.035)*smooth((.205-z)/.065)*smooth((-.048-y)/.040)
 crest=smooth((z-.23)/.055)*smooth((.076-abs(x))/.035)*smooth((-.048-y)/.035)
 return Vector((-.0065*tail,.0025*tail,.010*tail+.0040*crest))
names=('V17 separated swept forehead lock','V22 independently swept asymmetric wave','V22 flowing finer asymmetric','V39 distinct fine forelock','V52 contoured crest ridge','V52 continuous crest strand','V23 contoured swept root')
changed=0;affected=0;points=[]
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(o.name.startswith(k) for k in names):continue
 inv=o.matrix_world.inverted();n=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p);q=p+d
   if d.length>.00004:v.co=inv@q;n+=1
   if -.085<q.x<.085 and .215<q.z<.33 and q.y<-.035:points.append(q)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p);q=p+d
    if d.length>.00004:v.co=(*(inv@q),1);n+=1
    if -.085<q.x<.085 and .215<q.z<.33 and q.y<-.035:points.append(q)
 if n:affected+=1;changed+=n
# Build local front surface envelope in x/z from the existing real hair fiber points (no image). Prefer very front strands.
grid={}
step=.0014
for p in points:
 k=(round(p.x/step),round(p.z/step))
 if k not in grid or p.y<grid[k].y:grid[k]=p
assert len(grid)>200,(len(grid),len(points))
kd=KDTree(len(grid));P=list(grid.values())
for i,p in enumerate(P):kd.insert(Vector((p.x,p.z,0)),i)
kd.balance()
def support(x,z):
 near=kd.find_n(Vector((x,z,0)),8)
 if not near or near[0][2]>.0030:return None
 local=[(P[i].y,d) for _,i,d in near if d<.0045]
 if not local:return None
 # Front outer envelope rather than buried mesh surface; avoid one isolated flyaway artifact.
 ys=sorted(y for y,d in local);y=float(np.percentile(ys,25))
 return Vector((x,y,z))
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.43;return m
core=mat('V67 natural swept warm auburn ridge volume',(.028,.007,.012),.36)
mats=[mat('V67 actual crest fiber shade '+str(i),c,r) for i,(c,r) in enumerate([((.031,.007,.011),.35),((.055,.012,.021),.33),((.076,.022,.037),.30),((.108,.035,.054),.33),((.036,.009,.018),.40)])]
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(g,n=15):
 g=list(map(Vector,g));return [cat(g[max(0,i-1)],g[i],g[i+1],g[min(len(g)-1,i+2)],j/n) for i in range(len(g)-1) for j in range(n)]+[g[-1]]
groups=0;threads=0;supportcount=0
# Art-direct 6 independent swept clumps around source raised crown. Their high points follow the current front fiber envelope.
for k in range(6):
 off=(k-2.5)*.0046
 G=[(.043+off*.52,.267+off*.55),(.026+off*.78,.285+off*.65),(.002+off*.82,.294+off*.57),(-.024+off*.58,.279+off*.65),(-.044+off*.32,.253+off*.48),(-.059+off*.17,.233+off*.27)]
 C=sample(G);rows=[]
 for j,p in enumerate(C):
  tangent=C[min(j+1,len(C)-1)]-C[max(0,j-1)];tangent.normalize();n=Vector((-tangent.y,tangent.x));t=j/(len(C)-1);wd=.0028*(.3+.7*math.sin(math.pi*t)**.7);row=[]
  for i in range(9):
   q=(i-4)/4;u=p+n*(wd*q);h=support(u.x,u.y)
   if h is None:row=[];break
   h.y-=.0004+.00235*(max(0,1-q*q)**.88)*math.sin(math.pi*t)**.66;row.append(h)
  if len(row)==9:rows.append((j,row))
 # Only contiguous supported spans, no unsupported painted stroke or floating hair geometry.
 seg=[]
 for j,row in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,row))
 if not seg:continue
 S=max(seg,key=len)
 if len(S)<24:continue
 V=[q for _,row in S for q in row];F=[]
 for j in range(len(S)-1):
  for i in range(8):a=j*9+i;F.append((a,a+1,a+10,a+9))
 me=bpy.data.meshes.new('V67 actual outer crest glossy flowing ridge '+str(k));me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(core)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('independently sculpted curved strand volume','SOLIDIFY');so.thickness=.00050;so.offset=-1
 cu=bpy.data.curves.new('V67 individual front outer crest fiber family '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000035;cu.bevel_resolution=0
 for m in mats:cu.materials.append(m)
 for i in range(150):
  u=random.uniform(0,7.999);phase=random.uniform(0,math.tau);sp=cu.splines.new('POLY');sp.points.add(len(S)-1);sp.material_index=random.choices(range(5),[4,3,1.9,.7,3])[0]
  for j,(v,(_,row)) in enumerate(zip(sp.points,S)):
   t=j/(len(S)-1);x=max(0,min(7.999,u+.18*math.sin(phase+t*math.tau)));a=int(x);q=row[a].lerp(row[a+1],x-a);q.y-=.00025+.00010*math.sin(math.pi*t);v.co=(*q,1);v.radius=max(.09,.9*(1-.87*t**4))
  threads+=1
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);groups+=1;supportcount+=len(V)
assert groups>=3,(groups,supportcount)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v67-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v67.blend'),compress=True)
(R/'front-crest-study-v67.json').write_text(json.dumps({'actual_existing_hair_points_reposed':changed,'affected_existing_objects':affected,'existing_front_hair_envelope_samples':len(grid),'new_outer_supported_ridges':groups,'new_real_fiber_paths':threads,'ridge_actual_support_vertices':supportcount,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=850;s.render.resolution_y=1020;s.cycles.samples=28;s.render.filepath=str(R/'v67-portrait.png');bpy.ops.render.render(write_still=True)
