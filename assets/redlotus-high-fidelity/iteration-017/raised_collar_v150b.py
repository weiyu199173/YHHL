# Additional fit after actual V150 profile: still excessive visible rear/side skin.
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v150.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections['04 Neck collar and circular ornaments'];ob=s.objects['V47 independently fitted narrow high collar'];me=ob.data
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear()
N=128;J=28;assert len(me.vertices)==N*J
old=[ob.matrix_world@v.co for v in me.vertices];new=[];miss=0;maxd=0;ranges=[]
for j in range(J):
 t=j/(J-1)
 for k in range(N):
  p=old[j*N+k];a=math.tau*k/N;d=Vector((math.cos(a),math.sin(a),0));front=max(0,-math.sin(a));back=max(0,math.sin(a))
  add=.001+.023*(1-front)**2+.006*back
  z=p.z+add*t**1.10
  q,n,idx,dist=T.ray_cast(Vector((0,-.004,z)),d);o,nn,ii,dd=T.ray_cast(Vector((0,-.004,p.z)),d)
  if q is None or o is None or not .012<dist<max(.14,dd+.018):
   r=p.copy();miss+=1
  else:
   offset=max(.0025,min(.0055,(p-o).dot(d)));r=q+offset*d
  new.append(r);maxd=max(maxd,(r-p).length)
assert miss<30,miss
inv=ob.matrix_world.inverted()
for v,p in zip(me.vertices,new):v.co=inv@p
me.update()
bindings=0
for ring in col.objects:
 if ring.hide_render or ring.type!='CURVE' or not ring.name.startswith(('V47 genuine narrow curved collar binding ','V129 independent fine collar decorative binding ')):continue
 j=int(ring.name.split()[-1]);M=ring.matrix_world;ri=M.inverted()
 for sp in ring.data.splines:
  if sp.type!='POLY':continue
  assert len(sp.points)==N
  for k,v in enumerate(sp.points):v.co=(*(ri@(M@Vector(v.co[:3])+new[j*N+k]-old[j*N+k])),1);bindings+=1
assert bindings==896 and len(bpy.data.images)==5
s.render.filepath='//v150b-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v150b.blend'),compress=True)
(R/'raised-collar-study-v150b.json').write_text(json.dumps({'actual_second_fit_vertices':len(new),'actual_support_misses':miss,'maximum_displacement_mm':maxd*1000,'additional_anterior_raise_mm':1,'additional_side_raise_mm':24,'additional_rear_raise_mm':30,'actual_binding_points_followed':bindings,'draft_not_accepted':True},indent=2))
