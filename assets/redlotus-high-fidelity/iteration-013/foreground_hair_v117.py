import bpy,json,math,random,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v116.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];random.seed(117)
P=[]
names=('V17 true fitted continuous','V17 separated swept forehead lock','V22 independently swept asymmetric wave','V67 actual outer crest','V52 contoured crest ridge')
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(o.name.startswith(k) for k in names):continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if -.090<p.x<.095 and .196<p.z<.325 and p.y<-.034:P.append(p)
assert len(P)>500
grid={};step=.0013
for p in P:
 k=(round(p.x/step),round(p.z/step))
 if k not in grid or p.y<grid[k].y:grid[k]=p
Q=list(grid.values());kd=KDTree(len(Q))
for i,p in enumerate(Q):kd.insert(Vector((p.x,p.z,0)),i)
kd.balance()
def support(x,z):
 near=kd.find_n(Vector((x,z,0)),9)
 if not near or near[0][2]>.0032:return None
 ys=sorted(Q[i].y for _,i,d in near if d<.0045)
 if len(ys)<2:return None
 return Vector((x,float(np.percentile(ys,25)),z))
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.77;b.inputs['Specular IOR Level'].default_value=.39;return m
core=mat('V117 sculpted natural swept auburn lock',(.032,.007,.013),.40)
mats=[mat('V117 actual foreground filament shade '+str(i),c,r) for i,(c,r) in enumerate([((.025,.005,.010),.43),((.044,.010,.017),.38),((.065,.018,.029),.37),((.098,.030,.048),.40)])]
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def samples(G,n=16):
 G=list(map(Vector,G));return [cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],j/n) for i in range(len(G)-1) for j in range(n)]+[G[-1]]
stats=[]
for k in range(6):
 off=(k-2.5)*.0048
 G=[(.043+off*.45,.277+off*.69),(.021+off*.62,.283+off*.60),(-.005+off*.71,.269+off*.58),(-.029+off*.65,.244+off*.57),(-.048+off*.36,.216+off*.42),(-.058+off*.2,.202+off*.3)]
 C=samples(G);rows=[]
 for j,p in enumerate(C):
  t=j/(len(C)-1);tang=(C[min(j+1,len(C)-1)]-C[max(0,j-1)]).normalized();n=Vector((-tang.y,tang.x));wd=.0031*(.31+.69*math.sin(math.pi*t)**.65)
  row=[]
  for i in range(11):
   u=(i-5)/5;q=p+n*(wd*u);h=support(q.x,q.y)
   if h is None:row=[];break
   h.y-=.0005+.0020*(1-u*u)*math.sin(math.pi*t)**.66;row.append(h)
  if len(row)==11:rows.append((j,row))
 seg=[]
 for j,row in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,row))
 if not seg:continue
 S=max(seg,key=len)
 if len(S)<24:continue
 V=[p for _,row in S for p in row];F=[]
 for j in range(len(S)-1):
  for i in range(10):
   a=j*11+i;F.append((a,a+1,a+12,a+11))
 me=bpy.data.meshes.new('V117 independently sculpted supported front hair wave '+str(k));me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(core)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Separate naturally curved hair volume','SOLIDIFY');so.thickness=.0005;so.offset=-1
 cu=bpy.data.curves.new('V117 finer actual front flowing strand family '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000032;cu.bevel_resolution=0
 for m in mats:cu.materials.append(m)
 for i in range(100):
  u=random.uniform(0,9.999);ph=random.uniform(0,math.tau);sp=cu.splines.new('POLY');sp.points.add(len(S)-1);sp.material_index=random.choices(range(4),[4,3,2,.6])[0]
  for j,(v,(_,row)) in enumerate(zip(sp.points,S)):
   t=j/(len(S)-1);x=max(0,min(9.999,u+.17*math.sin(ph+t*math.tau)));a=int(x);p=row[a].lerp(row[a+1],x-a);p.y-=.00030+.00008*math.sin(math.pi*t);v.co=(*p,1);v.radius=max(.07,.95*(1-.85*t**5))
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
 stats.append({'lock':k,'actual_supported_rows':len(S),'actual_mesh_vertices':len(V),'physical_fibers':100})
assert len(stats)>=3 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v117-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v117.blend'),compress=True)
(R/'foreground-hair-study-v117.json').write_text(json.dumps({'existing_actual_frontal_hair_envelope_samples':len(Q),'actual_new_lock_stats':stats,'draft_not_accepted':True},indent=2))
