import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd()
def sample(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 dg=bpy.context.evaluated_depsgraph_get();body=bpy.data.objects['Continuous organic body and flexible suit'];ev=body.evaluated_get(dg);me=ev.to_mesh()
 b=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear()
 names=[o.name for o in bpy.data.collections['RED LOTUS • editable character'].all_objects if o.type=='MESH' and ((o.name.startswith('V53 fitted cheek inlay') or o.name.startswith('V47 independently fitted narrow high collar') or o.name.startswith('V260 independent anatomical rear and side high collar cuff')) or 'native isolated' in o.name and any(s in o.name.lower()for s in ('cornea','eye','globe')))]
 res={}
 for name in names:
  o=bpy.data.objects[name];v=o.evaluated_get(dg);me=v.to_mesh();points=[o.matrix_world@x.co for x in me.vertices];ds=[]
  for p in points:
   hit,n,_,_=b.find_nearest(p);ds.append((p-hit).dot(n) if hit is not None else 100.)
  res[name]=np.array(ds);v.to_mesh_clear()
 return res
a=sample(271);b=sample(272);assert len(a)>=4 and set(a)==set(b)
records=[]
for n in sorted(a):
 x=a[n];y=b[n];assert x.shape==y.shape
 new=(x>.0005)&(y<-.0005)
 records.append({'object':n,'evaluated_vertices':len(x),'before_signed_distance_mm_percentiles':(np.percentile(x,[0,5,50,95,100])*1000).tolist(),'after_signed_distance_mm_percentiles':(np.percentile(y,[0,5,50,95,100])*1000).tolist(),'new_clear_to_penetrating_samples':int(new.sum()),'max_absolute_signed_change_mm':float(abs(y-x).max()*1000)})
assert not any(r['new_clear_to_penetrating_samples'] for r in records),records
out={'actual_objects':records,'actual_test':'nearest oriented evaluated body surface, static neutral pose only; existing embedded implant seats are intentional, not a dynamic collision guarantee'}
json.dump(out,open('face-attachment-invariant-v272.json','w'),indent=2);print(records)
