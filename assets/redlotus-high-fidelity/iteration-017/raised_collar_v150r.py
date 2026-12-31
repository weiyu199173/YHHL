import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v149.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections['04 Neck collar and circular ornaments'];ob=s.objects['V47 independently fitted narrow high collar'];me=ob.data
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return T
T=tree(body);N=128;J=28;assert len(me.vertices)==N*J
old=[ob.matrix_world@v.co for v in me.vertices];new=[];miss=0;maxd=0
# The genuine V149 profile reveals the source's black collar should rise higher at rear and side,
# covering more of the bare neck, while the anterior top preserves space under chin and lips.
# Reproject the actual existing 28×128 cloth surface to the continuous real neck, preserving independent geometry.
for j in range(J):
 t=j/(J-1)
 for k in range(N):
  p=old[j*N+k];a=math.tau*k/N;d=Vector((math.cos(a),math.sin(a),0));front=max(0,-math.sin(a));back=max(0,math.sin(a))
  add=.004+.014*(1-front)**1.8+.008*back
  z=p.z+add*t**1.12
  q,n,idx,dist=T.ray_cast(Vector((0,-.004,z)),d);o,nn,ii,dd=T.ray_cast(Vector((0,-.004,p.z)),d)
  if q is None or o is None or not .012<dist<max(.14,dd+.015):
   r=p.copy();miss+=1
  else:
   offset=max(.0025,min(.0055,(p-o).dot(d)));r=q+offset*d
  new.append(r);maxd=max(maxd,(r-p).length)
assert miss<60,(miss,len(new))
inv=ob.matrix_world.inverted()
for v,p in zip(me.vertices,new):v.co=inv@p
me.update()
# Move every already independent actual collar binding alongside the regenerated cloth row; no
# changes to the round neck ornaments, their support, or the face/eye geometry.
npts=0;bindings={}
for ring in col.objects:
 if ring.hide_render or ring.type!='CURVE' or not ring.name.startswith(('V47 genuine narrow curved collar binding ','V129 independent fine collar decorative binding ')):continue
 j=int(ring.name.split()[-1]);assert 0<=j<J;M=ring.matrix_world;ri=M.inverted()
 for sp in ring.data.splines:
  if sp.type!='POLY':continue
  assert len(sp.points)==N
  for k,v in enumerate(sp.points):
   p=M@Vector(v.co[:3]);q=p+(new[j*N+k]-old[j*N+k]);v.co=(*(ri@q),1);npts+=1
 bindings[ring.name]=N
assert len(bindings)==7 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v150-neck-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v150.blend'),compress=True)
(R/'raised-collar-study-v150.json').write_text(json.dumps({'actual_collar_vertices':len(new),'actual_support_misses':miss,'max_displacement_mm':maxd*1000,'top_anterior_raise_mm':4,'top_lateral_raise_mm':18,'top_posterior_raise_mm':26,'actual_independent_binding_curves':bindings,'actual_binding_points_reposed':npts,'organic_skin_and_round_neck_ornaments_unchanged':True,'draft_not_accepted':True},indent=2))
