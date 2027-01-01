import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'));r={}
def info(v):
 return [float(x)for x in np.quantile(v,[0,.1,.5,.9,1])]
for i in range(6):
 o=bpy.data.objects[f'V67 actual outer crest glossy flowing ridge {i}'];m=o.data;P=np.array([o.matrix_world@v.co for v in m.vertices]);rows=P.reshape(76,9,3)
 # open 9-vertex-wide ribbon (8 faces per row pair), not a closed tube.
 width=np.linalg.norm(np.diff(rows,axis=1),axis=2).sum(1)
 bvh=BVHTree.FromPolygons([Vector(p)for p in P],[list(p.vertices)for p in m.polygons])
 fiber=bpy.data.objects[f'V67 individual front outer crest fiber family {i}'];F=np.array([[fiber.matrix_world@Vector(p.co[:3])for p in s.points]for s in fiber.data.splines]);assert F.shape==(150,76,3)
 # sign normal chosen consistently from head center to surface; actual nearest ribbon.
 sig=[];dist=[];rowsig=[]
 for j,row in enumerate(F.transpose(1,0,2)):
  ss=[];ds=[]
  for p in row:
   q,n,idx,d=bvh.find_nearest(Vector(p))
   if q is None:continue
   if n.dot(q-Vector((0,-.012,.21)))<0:n=-n
   ss.append((Vector(p)-q).dot(n)*1000);ds.append(d*1000)
  sig.extend(ss);dist.extend(ds);rowsig.append({'row':j,'ribbon_width_mm':width[j]*1000,'fiber_signed_quantiles_mm':info(ss),'fiber_nearest_distance_mm':info(ds),'fraction_under_surface':sum(s<-.03 for s in ss)/len(ss)})
 s=np.asarray(sig);d=np.asarray(dist)
 r[o.name]={'native_ribbon_rows':76,'native_ribbon_cols':9,'actual_fiber_paths':150,'fiber_points':len(sig),'ribbon_width_quantiles_mm':info(width*1000),'outward_signed_mm':info(s),'nearest_distance_mm':info(d),'fraction_under_surface_by_more_than_30um':float((s<-.03).mean()),'fraction_above_surface_by_more_than_30um':float((s>.03).mean()),'rows':rowsig}
(R/'v67-fiber-fit-v269.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:{x:y for x,y in v.items()if x!='rows'}for k,v in r.items()},indent=2))
