import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v123.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
def smooth1(a,n=9):
 out=a.copy()
 for _ in range(n):
  q=out.copy();out[1:-1]=.25*q[:-2]+.50*q[1:-1]+.25*q[2:]
 return out
def envelope(a,minimum):
 # Preserve actual exterior support while keeping low-frequency silhouette smooth; do not chase a raw
 # per-row surface discontinuity. If a support sample is above smoothed shape, lift neighboring points
 # with a compact 1D gaussian envelope, retaining actual support clearance.
 q=a.copy()
 for i in range(len(q)):
  if minimum[i]>q[i]:
   d=minimum[i]-q[i];w=np.exp(-((np.arange(len(q))-i)/5.0)**2)
   q+=d*w
 return q
def mat(n,c,r,m):
 x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return x
silver=mat('V124 continuous warm silver shoulder trim',(.56,.60,.63),.31,.77);dark=mat('V124 narrow graphite welt',(.020,.025,.030),.48,.40)
def mesh(n,A,m,col):
 J,K,_=A.shape;V=A.reshape(-1,3);F=[(j*K+k,j*K+k+1,(j+1)*K+k+1,(j+1)*K+k) for j in range(J-1) for k in range(K-1)]
 me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent rounded cosmetic laminate','SOLIDIFY');so.thickness=.0013;so.offset=0
 be=o.modifiers.new('Fine edge bevel','BEVEL');be.width=.0004;be.segments=3
 return len(V),len(F)
def curve(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.0007;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];base=[o for o in col.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(tag+' V46 arched asymmetric layered shoulder | ')];ts=[tree(o) for o in base]
 def ray(axis,sign,x,other):
  origin=Vector((x,0,0));direction=Vector((0,0,0));origin[axis]=sign*.7;origin[3-axis]=other;direction[axis]=-sign
  hits=[]
  for t in ts:
   p,n,k,d=t.ray_cast(origin,direction)
   if p is not None:hits.append(sign*p[axis])
  return max(hits) if hits else None
 st={}
 for sid,lbl in [(-1,'front'),(1,'back')]:
  old=s.objects[tag+' V94 truly face-visible crescent '+lbl];a=np.array([tuple(old.matrix_world@v.co) for v in old.data.vertices]);assert len(a)%11==0;a=a.reshape(-1,11,3)
  # Smooth planar front/back silhouette using original 3D ribbon footprint; preserve width and endpoints.
  for k in range(11):a[:,k,2]=smooth1(a[:,k,2],16)
  minarr=np.full(a.shape[:2],-1.)
  for j in range(len(a)):
   for k in range(11):
    hit=ray(1,sid,float(a[j,k,0]),float(a[j,k,2]))
    minarr[j,k]=sid*a[j,k,1] if hit is None else hit+.0021
  for k in range(11):a[:,k,1]=sid*envelope(smooth1(sid*a[:,k,1],18),minarr[:,k])
  # A second cross-width smoothing pass for smooth material highlights while enforcing true support.
  for j in range(len(a)):
   q=smooth1(sid*a[j,:,1],4);a[j,:,1]=sid*np.maximum(q,minarr[j])
  v,f=mesh(tag+' V124 smooth continuous front-back shoulder silver trim '+lbl,a,silver,col)
  curve(tag+' V124 dark lower shoulder welt '+lbl,a[:,0,:]+np.array([0,sid*.001,.0]),dark,col)
  hide(old);welt=s.objects.get(tag+' V94 actual lower silver crescent welt '+lbl)
  if welt:hide(welt)
  st[lbl]={'real_mesh_vertices':v,'faces':f,'min_sampled_outward_clearance_mm':float(np.min((sid*a[:,:,1]-minarr)[minarr>-1]))*1000}
 # Smooth separate topmost small silver plate from retained footprint; actual outer assembly vertical surfaces used.
 old=s.objects[tag+' V109R actual topmost shell fitted shoulder silver plate'];a=np.array([tuple(old.matrix_world@v.co) for v in old.data.vertices]);assert len(a)%31==0;a=a.reshape(-1,31,3)
 for k in range(31):a[:,k,1]=smooth1(a[:,k,1],14)
 mn=np.full(a.shape[:2],-1.)
 for j in range(len(a)):
  for k in range(31):
   h=ray(2,1,float(a[j,k,0]),float(a[j,k,1]));mn[j,k]=a[j,k,2] if h is None else h+.0031
 for k in range(31):a[:,k,2]=envelope(smooth1(a[:,k,2],18),mn[:,k])
 for j in range(len(a)):a[j,:,2]=np.maximum(smooth1(a[j,:,2],6),mn[j])
 v,f=mesh(tag+' V124 smooth silver upper shoulder insert',a,silver,col)
 for k in (0,-1):curve(tag+' V124 graphite top shoulder welt '+str(k),a[:,k,:]+np.array([0,0,.0009]),dark,col)
 hide(old)
 for k in (0,-1):
  ob=s.objects.get(tag+' V109R actual upper panel narrow dark welt '+str(k))
  if ob:hide(ob)
 st['top']={'real_mesh_vertices':v,'faces':f,'min_sampled_outward_clearance_mm':float(np.min(a[:,:,2]-mn))*1000}
 stats[tag]=st
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v124-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v124.blend'),compress=True)
(R/'shoulder-smooth-study-v124.json').write_text(json.dumps({'sides':stats,'support_samples_not_full_collision_proof':True,'draft_not_accepted':True},indent=2))
