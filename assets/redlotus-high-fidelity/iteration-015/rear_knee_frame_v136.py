import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v135.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r,m):
 o=bpy.data.materials.new(n);o.use_nodes=True;p=o.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m;return o
silver=mat('V136 wider satin silver rear knee cosmetic inlay',(.51,.56,.59),.34,.78);dark=mat('V136 graphite flexible visual surround',(.018,.023,.029),.47,.38);red=mat('V136 subtle deep crimson side knee decorative welt',(.16,.008,.015),.44,.31)
def mesh(n,A,m,col,thick):
 J,K,_=A.shape;V=A.reshape(-1,3);F=[(j*K+k,j*K+k+1,(j+1)*K+k+1,(j+1)*K+k) for j in range(J-1) for k in range(K-1)]
 me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Separate cosmetic surface thickness','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('Rounded edge','BEVEL');be.width=.00048;be.segments=3
 return len(V),len(F)
def tube(n,P,r,m,col,cyclic=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyclic
 for v,q in zip(sp.points,P):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
body=tree(s.objects['Continuous organic body and flexible suit']);gar=tree(s.objects['V38 dense anatomical sculpted flexible suit shell']);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell'];old=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V120R')]
 assert len(old)==3,len(old)
 ts=[body,gar]
 for o in col.objects:
  if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('shin guard | core','rear calf contoured black shell','shin guard | back','shin guard | outer_side','dark rear knee segmentation')):ts.append(tree(o))
 def ray(x,z):
  H=[]
  for T in ts:
   p,n,k,d=T.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
   if p is not None:H.append(p)
  return max(H,key=lambda p:p.y) if H else None
 def sample(z0,z1,wide,offset,J,K):
  rows=[]
  for j,z in enumerate(np.linspace(z0,z1,J)):
   t=j/(J-1);cx=sg*(.082+.004*t);hw=wide*(.79+.21*math.sin(math.pi*t)**.55)*(1-.14*t**3)
   row=[]
   for i in range(K):
    x=cx+hw*(2*i/(K-1)-1);p=ray(x,float(z))
    if p is None:row=[];break
    p.y+=offset+.0006*math.sin(math.pi*i/(K-1));row.append(tuple(p))
   if len(row)==K:rows.append((j,row))
  ss=[]
  for j,row in rows:
   if not ss or j!=ss[-1][-1][0]+1:ss.append([])
   ss[-1].append((j,row))
  seg=max(ss,key=len);assert len(seg)>=J*.9,(tag,len(seg),J)
  A=np.asarray([row for j,row in seg]);mn=A[:,:,1].copy();y=mn.copy()
  # actual support-constrained smoothing of rounded outer face: never move below sampled outer envelope.
  for _ in range(12):
   q=y.copy();y[1:-1,1:-1]=.50*q[1:-1,1:-1]+.125*(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])
  y=np.maximum(y,mn)
  A[:,:,1]=y
  return A
 surround=sample(-.990,-1.089,.027,.0022,61,33);inlay=sample(-.996,-1.083,.023,.0059,61,31)
 v1,f1=mesh(tag+' V136 larger actual shaped dark rear knee surround',surround,dark,col,.0021)
 v2,f2=mesh(tag+' V136 wider actual satin silver rear knee insert',inlay,silver,col,.0017)
 P=list(surround[:,-1,:])+list(reversed(surround[-1,:,:]))+list(reversed(surround[:,0,:]));P=[Vector(q)+Vector((0,.0015,0)) for q in P]
 tube(tag+' V136 physical U-shaped outer silver rear trim',P,.0012,silver,col)
 Q=list(inlay[0,:,:]);tube(tag+' V136 dark red upper cosmetic accent',[Vector(q)+Vector((0,.0011,.001)) for q in Q],.0010,red,col)
 for o in old:hide(o)
 stats[tag]={'archived_previous_pieces':len(old),'actual_surround_vertices':v1,'actual_surround_faces':f1,'actual_insert_vertices':v2,'actual_insert_faces':f2,'actual_outer_border_points':len(P),'sampled_support_surfaces':len(ts),'not_full_collision_proof':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v136-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v136.blend'),compress=True)
(R/'rear-knee-frame-study-v136.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
