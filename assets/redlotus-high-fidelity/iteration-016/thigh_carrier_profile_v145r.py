import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v144.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
T=[tree(s.objects[n]) for n in ('V38 dense anatomical sculpted flexible suit shell','Continuous organic body and flexible suit')]
def at(sg,y,z):
 H=[]
 for tr in T:
  p,n,k,d=tr.ray_cast(Vector((sg*.088,y,z)),Vector((sg,0,0)))
  if p is not None and .100<sg*p.x<.196 and .005<d<.108:H.append(p)
 return max(H,key=lambda p:sg*p.x) if H else None
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
dark=mat('V145R graphite decorative outer thigh extension',(.024,.032,.038),.47,.47);silver=mat('V145R satin cosmetic lower edge',(.30,.38,.44),.39,.71)
def mesh(n,A,m,col):
 J,K,_=A.shape;V=A.reshape(-1,3);F=[(j*K+k,j*K+k+1,(j+1)*K+k+1,(j+1)*K+k) for j in range(J-1) for k in range(K-1)]
 me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=ob.modifiers.new('Independent decorative shell thickness','SOLIDIFY');so.thickness=.0018;so.offset=0
 be=ob.modifiers.new('Small decorative edge bevel','BEVEL');be.width=.00045;be.segments=3
 return len(V),len(F)
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.0009;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10A '+label+' thigh and slanted leg band'];group=[o for o in col.objects if not o.hide_render and o.type=='MESH' and o.name.startswith(tag+' V15 fitted thigh decorative carrier')]
 assert len(group)>=12,(tag,len(group))
 top=max((o.matrix_world@Vector(p)).z for o in group for p in o.bound_box);bot=min((o.matrix_world@Vector(p)).z for o in group for p in o.bound_box);moved=0;miss=0
 factor=1.25
 for o in group:
  C=center(o);zs=[(o.matrix_world@Vector(p)).z for p in o.bound_box];span=max(zs)-min(zs);f=factor if span>.030 else 1.0
  newcenter=top+(C.z-top)*factor;inv=o.matrix_world.inverted()
  c0=at(sg,C.y,C.z);c1=at(sg,C.y,newcenter);dx=(c1.x-c0.x) if c0 is not None and c1 is not None else 0
  for v in o.data.vertices:
   p=o.matrix_world@v.co;q=p.copy();q.z=newcenter+(p.z-C.z)*f
   a=at(sg,p.y,p.z);b=at(sg,p.y,q.z)
   if a is not None and b is not None:q.x+=b.x-a.x;moved+=1
   else:q.x+=dx;miss+=1
   assert abs(q.x-p.x)<.032,(o.name,tuple(p),tuple(q))
   v.co=inv@q
  o.data.update()
 bpy.context.view_layer.update();newbot=min((o.matrix_world@Vector(p)).z for o in group for p in o.bound_box)
 # Real fitted narrow graphite strip beneath existing dark housing; source side design continues down
 # the thigh. Fine silver welt kept independently editable and nonfunctional.
 J,K=41,17;rows=[]
 for j,z in enumerate(np.linspace(newbot+.006,newbot-.074,J)):
  t=j/(J-1);cy=-.005+.005*t;w=.009*(.92+.08*math.sin(math.pi*t))*(1-.42*t**3);row=[]
  for y in np.linspace(cy-w,cy+w,K):
   p=at(sg,float(y),float(z))
   if p is None:row=[];break
   p.x+=sg*(.0034+.0004*math.sin(math.pi*(y-cy+w)/(2*w)));row.append(tuple(p))
  if len(row)==K:rows.append(row)
 assert len(rows)>=35,(tag,len(rows))
 A=np.array(rows);nv,nf=mesh(tag+' V145R actual fitted lower thigh decorative extension',A,dark,col)
 tube(tag+' V145R narrow actual lower thigh silver edge',[Vector(r[0])+Vector((sg*.0009,0,0)) for r in A],silver,col)
 stats[tag]={'actual_existing_carrier_parts':len(group),'old_height_mm':(top-bot)*1000,'new_height_mm':(top-newbot)*1000,'actual_lateral_support_points':moved,'fallback_center_support_points':miss,'new_actual_extension_vertices':nv,'new_actual_extension_faces':nf}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v145r-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v145r.blend'),compress=True)
(R/'thigh-carrier-study-v145r.json').write_text(json.dumps({'sides':stats,'rejected_v145_reason':'outer side ray incorrectly hit separate hand/arm region in true rear render; inner leg-origin and limited real x prevents that','draft_not_accepted':True},indent=2))
