import bpy,json,math,random,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v112.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];random.seed(113)
# Actual independent rear hair lock surface envelope from saved 3D geometry, no source image projection.
P=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock')):continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if p.y>.035 and -.20<p.z<.29 and abs(p.x)<.12:P.append(p)
assert len(P)>1000
grid={};step=.0018
for p in P:
 k=(round(p.x/step),round(p.z/step))
 if k not in grid or p.y>grid[k].y:grid[k]=p
Q=list(grid.values());kd=KDTree(len(Q))
for i,p in enumerate(Q):kd.insert(Vector((p.x,p.z,0)),i)
kd.balance()
def support(x,z):
 near=kd.find_n(Vector((x,z,0)),9)
 if not near or near[0][2]>.004:return None
 ys=sorted(Q[i].y for _,i,d in near if d<.006)
 if len(ys)<2:return None
 return Vector((x,float(np.percentile(ys,70)),z))
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.38;return m
core=mat('V113 warm burgundy sculpted rear ribbon lock',(.044,.010,.019),.40)
mats=[mat('V113 natural rear physical filament '+str(i),c,r) for i,(c,r) in enumerate([((.028,.006,.011),.43),((.054,.014,.026),.37),((.085,.026,.042),.36),((.110,.035,.056),.39)])]
stats=[]
for k in range(5):
 phase=k*.77;X=(k-2)*.014;rows=[]
 for j in range(111):
  t=j/110;z=.245-.40*t;center=X*(.52+.62*math.sin(math.pi*t)**.6)+.009*math.sin(2.1*math.tau*t+phase)*math.sin(math.pi*t)
  wd=.0037*(.30+.70*math.sin(math.pi*t)**.67)*(1-.72*t**5)
  row=[]
  for i in range(11):
   q=(i-5)/5;p=support(center+wd*q,z)
   if p is None:row=[];break
   p.y+=.0007+.0029*(1-q*q)*math.sin(math.pi*t)**.64
   row.append(p)
  if len(row)==11:rows.append((j,row))
 seg=[]
 for j,row in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,row))
 if not seg:continue
 S=max(seg,key=len)
 if len(S)<28:continue
 V=[p for _,row in S for p in row];F=[]
 for j in range(len(S)-1):
  for i in range(10):
   a=j*11+i;F.append((a,a+1,a+12,a+11))
 me=bpy.data.meshes.new('V113 physical rear burgundy flowing sculpted ridge '+str(k));me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(core)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent sculpted hair volume','SOLIDIFY');so.thickness=.00055;so.offset=-1
 cu=bpy.data.curves.new('V113 natural separate rear red-brown fiber family '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000032;cu.bevel_resolution=0
 for m in mats:cu.materials.append(m)
 for i in range(90):
  u=random.uniform(0,9.999);ph=random.uniform(0,math.tau);sp=cu.splines.new('POLY');sp.points.add(len(S)-1);sp.material_index=random.choices(range(4),[4,3,2,.5])[0]
  for j,(v,(_,row)) in enumerate(zip(sp.points,S)):
   t=j/(len(S)-1);x=max(0,min(9.999,u+.2*math.sin(ph+t*math.tau)));a=int(x);p=row[a].lerp(row[a+1],x-a);p.y+=.0003+.0001*math.sin(math.pi*t);v.co=(*p,1);v.radius=max(.08,.95*(1-.84*t**4))
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
 stats.append({'lock':k,'actual_supported_rows':len(S),'actual_mesh_vertices':len(V),'physical_fiber_paths':90})
assert len(stats)>=3 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v113-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v113.blend'),compress=True)
(R/'rear-tress-study-v113.json').write_text(json.dumps({'real_existing_geometry_envelope_samples':len(Q),'new_lock_stats':stats,'draft_not_accepted':True},indent=2))
