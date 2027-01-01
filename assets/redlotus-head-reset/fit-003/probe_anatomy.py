"""Probe actual independent A01 source (not previous rejected face). Export
source-only geometry/closed-loop topology + anterior ray-sampled surface
cross sections for identifying lip and eyelid contact; no reference image."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'fitted female head'in o.name)
ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
V=np.array([v.co[:]for v in h.data.vertices])*1000;E=np.array([e.vertices[:]for e in h.data.edges]);h.data.calc_loop_triangles();T=np.array([t.vertices[:]for t in h.data.loop_triangles]);P=np.array([v.co[:]for v in m.vertices])*1000;ET=np.array([t.vertices[:]for t in m.loop_triangles]);b=BVHTree.FromPolygons([Vector(p)for p in P],ET.tolist(),all_triangles=True,epsilon=0)
# anterior surface depth, mouth region; if ray enters mouth slit, next hit is
# considerably deeper. X/Z numeric samples are from the mesh only.
xs=np.arange(-30,30.01,.5);zs=np.arange(-90,-48,.2)
depth=np.full((len(zs),len(xs)),np.nan)
for i,z in enumerate(zs):
 for j,x in enumerate(xs):
  pt,_,_,_=b.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200)
  if pt is not None:depth[i,j]=pt.y
# Eye front ray classification: actual visible eyelid aperture can be tested
# with separate eye BVH against head. Use rigid source eye shape.
eyes=[]
eb=[]
for o in s.objects:
 if o.type=='MESH'and 'eye.'in o.name:
  p=np.array([(o.matrix_world@v.co)[:]for v in o.data.vertices])*1000;o.data.calc_loop_triangles()
  t=[tuple(t.vertices)for t in o.data.loop_triangles]
  bb=BVHTree.FromPolygons([Vector(v)for v in p],t,all_triangles=True)
  cen=(p.min(0)+p.max(0))/2;eyes.append({'name':o.name,'center_mm':cen.tolist(),'bounds_mm':[p.min(0).tolist(),p.max(0).tolist()]});eb.append(bb)
eye_xs=np.arange(-49,49.01,.25);eye_zs=np.arange(-14,20.01,.25)
vis=np.zeros((len(eye_zs),len(eye_xs)),np.uint8)
for i,z in enumerate(eye_zs):
 for j,x in enumerate(eye_xs):
  origin=Vector((x,-120,z));di=Vector((0,1,0));head_hit,_,_,hd=b.ray_cast(origin,di,200)
  ed=min([r[3]for r in [q.ray_cast(origin,di,200)for q in eb] if r[0]is not None]or[1000])
  if ed<1000 and (head_hit is None or ed<hd):vis[i,j]=1
np.savez_compressed(D/'actual-anatomy-numeric.npz',base=V,edges=E,triangles=T,evaluated=P,eval_triangles=ET,mouth_x=xs,mouth_z=zs,mouth_depth=depth,eye_x=eye_xs,eye_z=eye_zs,eye_visible=vis)
json.dump({'eyes':eyes,'base_n':len(V),'evaluated_n':len(P),'evaluated_triangles':len(ET)},open(D/'anatomy-probe.json','w'),indent=2)
print('eyes',eyes)
# report mouth extent and slit depths at several x slices
for x in [0,5,10,15,20]:
 j=np.argmin(abs(xs-x));d=depth[:,j];mask=(zs>-80)&(zs<-60);v=d[mask];z=zs[mask];k=np.nanargmax(v);print('mouth x',x,'deepest y,z',v[k],z[k], 'samples around slit',[(round(z[q],2),round(v[q],2))for q in range(max(0,k-7),min(len(v),k+8))])
for eye in eyes:
 c=eye['center_mm'];sel=abs(eye_xs-c[0])<16;vz,ix=np.nonzero(vis[:,sel]);print('aperture',eye['name'],eye_xs[sel][ix].min(),eye_xs[sel][ix].max(),eye_zs[vz].min(),eye_zs[vz].max(), 'area mm2',len(vz)*.25**2)
