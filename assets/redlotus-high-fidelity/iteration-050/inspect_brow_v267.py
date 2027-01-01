import bpy,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='recovered-master-v266.blend')
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();e=body.evaluated_get(dg);m=e.to_mesh()
bvh=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=False)
d={}
for side in ('L','R'):
 o=bpy.data.objects['V250 balanced surface-rooted brow '+side];c=o.data
 p=[np.array([list(o.matrix_world@Vector(k.co[:3])) for k in s.points])for s in c.splines];r=np.array([a[0]for a in p]);tip=np.array([a[-1]for a in p]);allp=np.concatenate(p)
 bins=[]
 for xx in np.arange(.015,.074,.005):
  q=(np.abs(r[:,0])>=xx)&(np.abs(r[:,0])<xx+.005)
  if q.sum():bins.append({'x_mm_mid':float((xx+.0025)*1000),'count':int(q.sum()),'root_z_mm_pctl':(np.percentile(r[q,2],[0,10,50,90,100])*1000).tolist(),'root_y_mm_median':float(np.median(r[q,1])*1000),'tip_delta_z_mm_median':float(np.median(tip[q,2]-r[q,2])*1000)})
 dist=[]
 for a in r:
  h,n,_,_=bvh.find_nearest(Vector(a));dist.append((Vector(a)-h).dot(n))
 mats=[]
 for mat in c.materials:
  n=next(q for q in mat.node_tree.nodes if q.type=='BSDF_PRINCIPLED');mats.append({'name':mat.name,'base':list(n.inputs['Base Color'].default_value),'rough':n.inputs['Roughness'].default_value,'spec':n.inputs['Specular IOR Level'].default_value})
 d[side]={'name':o.name,'n':len(p),'point_count':sum(len(a)for a in p),'spline_types':sorted(set(s.type for s in c.splines)),'bevel_depth_mm':c.bevel_depth*1000,'root_box_mm':(np.stack([r.min(0),r.max(0)])*1000).tolist(),'all_box_mm':(np.stack([allp.min(0),allp.max(0)])*1000).tolist(),'root_signed_distance_mm_pctl':(np.percentile(dist,[0,5,50,95,100])*1000).tolist(),'length_mm_pctl':(np.percentile([np.linalg.norm(np.diff(a,axis=0),axis=1).sum() for a in p],[0,5,50,95,100])*1000).tolist(),'bins':bins,'materials':mats}
json.dump(d,open('brow-inventory-v267.json','w'),indent=2)
for k,v in d.items():print(k,v)
e.to_mesh_clear()
