import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v139.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return V,t
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V140 broad satin silver rear cosmetic forearm panel',(.46,.53,.58),.34,.81);dark=mat('V140 charcoal cosmetic panel welt',(.021,.027,.032),.46,.39)
def mesh(n,V,F,m,col):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent decorative panel thickness','SOLIDIFY');so.thickness=.0015;so.offset=0
 be=o.modifiers.new('Smooth decorative bevel','BEVEL');be.width=.00045;be.segments=3
 return o
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00085;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 arm=s.objects[tag+' forearm silver shell | inner_shell'];col=next(c for c in arm.users_collection if '08 ' in c.name)
 sources=[o for o in col.objects if o.type=='MESH' and not o.hide_render and (o==arm or 'rear forearm housing' in o.name.lower())]
 tr=[];allv=[]
 for o in sources:
  V,t=tree(o);tr.append(t);allv.extend(V)
 lo,hi=min(p.z for p in allv)+.018,max(p.z for p in allv)-.019;xl,xh=min(sg*p.x for p in allv),max(sg*p.x for p in allv)
 def ray(x,z):
  H=[]
  for t in tr:
   p,n,k,d=t.ray_cast(Vector((sg*x,.8,z)),Vector((0,-1,0)))
   if p is not None:H.append(p)
  return max(H,key=lambda p:p.y) if H else None
 rows=[]
 for j,z in enumerate(np.linspace(lo,hi,71)):
  t=j/70;seg=[];prev=False
  for x in np.linspace(xl-.003,xh+.003,145):
   p=ray(float(x),float(z))
   if p is None:prev=False;continue
   if not prev:seg.append([]);prev=True
   seg[-1].append(float(x))
  if not seg:continue
  S=max(seg,key=len);a,b=S[0],S[-1]
  if b-a<.018:continue
  low=a+(b-a)*(.52+.08*math.sin(math.pi*t));high=a+(b-a)*(.94-.015*math.sin(math.pi*t))
  P=[]
  for i in range(29):
   p=ray(low+(high-low)*i/28,float(z))
   if p is None:P=[];break
   p.y+=.0034+.0006*math.sin(math.pi*i/28);P.append(tuple(p))
  if len(P)==29:rows.append((j,P))
 seg=[]
 for j,P in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,P))
 S=max(seg,key=len);assert len(S)>48,(tag,len(S))
 A=np.array([P for j,P in S]);Y=A[:,:,1].copy();mn=Y.copy()
 for _ in range(8):
  q=Y.copy();Y[1:-1,1:-1]=.5*q[1:-1,1:-1]+.125*(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])
 A[:,:,1]=np.maximum(Y,mn)
 V=A.reshape(-1,3).tolist();F=[]
 for j in range(len(S)-1):
  for i in range(28):
   a=j*29+i;f=(a,a+1,a+30,a+29);F.append(f if sg>0 else tuple(reversed(f)))
 mesh(tag+' V140 broader actual curved rear silver forearm cosmetic panel',V,F,silver,col)
 tube(tag+' V140 physical graphite inner forearm panel edge',[Vector(row[0])+Vector((0,.0008,0)) for row in A],dark,col)
 old=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V112 ')]
 assert len(old)==2
 for o in old:hide(o)
 stats[tag]={'actual_support_objects':[o.name for o in sources],'actual_supported_rows':len(S),'actual_mesh_vertices':len(V),'actual_quad_faces':len(F),'archived_old_thin_rail':len(old),'sampled_support_not_collision_proof':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v140-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v140.blend'),compress=True)
(R/'rear-forearm-panel-study-v140.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
