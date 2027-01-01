"""Compare actual evaluated native curve sweep surfaces against the unchanged body.
Paired vertex indices are meaningful because spline/control order and sweep topology match."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd()
def snapshot(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'));dg=bpy.context.evaluated_depsgraph_get();body=bpy.data.objects['Continuous organic body and flexible suit'];ev=body.evaluated_get(dg);me=ev.to_mesh();tree=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear();res={}
 for k in ('L','R'):
  o=bpy.data.objects[f'V267 natural groomed brow {k}'];ev=o.evaluated_get(dg);me=ev.to_mesh();P=[o.matrix_world@v.co for v in me.vertices];D=[]
  for p in P:
   q,n,_,d=tree.find_nearest(p);D.append((p-q).dot(n)*1000)
  # Curve sweep order: actual polygons and vertex count unchanged.
  res[k]={'D':np.asarray(D),'verts':len(P),'faces':len(me.polygons),'polyverts':[tuple(p.vertices)for p in me.polygons]};ev.to_mesh_clear()
 return res
a=snapshot(275);b=snapshot(276);result=[]
for k in a:
 x,y=a[k],b[k];assert (x['verts'],x['faces'],x['polyverts'])==(y['verts'],y['faces'],y['polyverts'])
 u,v=x['D'],y['D'];new=(u>.005)&(v<-.01)
 r={'side':k,'evaluated_vertices':x['verts'],'evaluated_faces':x['faces'],'paired_topology_equal':True,'baseline_signed_distance_mm_range':[float(u.min()),float(u.max())],'candidate_signed_distance_mm_range':[float(v.min()),float(v.max())],'baseline_existing_below_minus_0p01_mm':int((u<-.01).sum()),'candidate_existing_below_minus_0p01_mm':int((v<-.01).sum()),'new_clear_to_penetrating_samples':int(new.sum()),'paired_signed_delta_mm_percentiles':np.percentile(v-u,[0,1,50,99,100]).tolist()}
 result.append(r)
(R/'brow-surface-proof-v276.json').write_text(json.dumps({'neutral_pose_actual_evaluated_sweep_samples':result,'clear_threshold_mm':.005,'penetration_threshold_mm':-.01,'not_dynamic_collision_guarantee':True},indent=2));print(result)
# Existing grooming can include intentional root seating; do not silently claim no
# new crossing. Report actual result for selection rather than suppressing it.
