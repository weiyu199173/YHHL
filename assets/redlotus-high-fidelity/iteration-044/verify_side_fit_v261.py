"""Verify actual loaded V260/V261 native ridge and fiber coordinates against
the unchanged actual evaluated supporting cap; no predicted-only distances."""
import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();r=json.load(open('side-ridge-relief-study-v261.json'))
def snapshot(v):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'));cap=bpy.data.objects[r['actual_support_mesh']];dg=bpy.context.evaluated_depsgraph_get();ev=cap.evaluated_get(dg);me=ev.to_mesh();p=[cap.matrix_world@q.co for q in me.vertices];bvh=BVHTree.FromPolygons(p,[tuple(f.vertices)for f in me.polygons])
 result={}
 for q in r['actual_changed_objects']:
  o=bpy.data.objects[q['object']];P=[]
  if o.type=='MESH':P=[o.matrix_world@v.co for v in o.data.vertices]
  elif o.type=='CURVE':
   for s in o.data.splines:
    if s.type=='BEZIER':
     for prop in ['co','handle_left','handle_right']:P.extend(o.matrix_world@Vector(getattr(v,prop)[:3])for v in s.bezier_points)
    else:P.extend(o.matrix_world@Vector(v.co[:3])for v in s.points)
  d=[];ss=[]
  for p0 in P:
   x,n,i,dist=bvh.find_nearest(p0);d.append(dist*1000);ss.append((p0-x).dot(n)*1000)
  result[o.name]=(np.array(P),np.array(d),np.array(ss))
 ev.to_mesh_clear();return result
a=snapshot('260');b=snapshot('261');reports=[];all0=[];all1=[];neg=0
for k,(p0,d0,s0)in a.items():
 p1,d1,s1=b[k];assert p0.shape==p1.shape;mask=np.linalg.norm(p1-p0,axis=1)>1e-6
 if mask.any():
  all0.extend(d0[mask]);all1.extend(d1[mask]);neg+=int((s1[mask]<-.01).sum())
  reports.append({'object':k,'actual_changed_coordinates':int(mask.sum()),'actual_nearest_distance_before_mm':[float(d0[mask].min()),float(np.median(d0[mask])),float(d0[mask].max())],'actual_nearest_distance_after_mm':[float(d1[mask].min()),float(np.median(d1[mask])),float(d1[mask].max())],'negative_signed_after':int((s1[mask]<-.01).sum())})
out={'baseline':'V260','candidate':'V261','actual_loaded_native_changed_coordinates':len(all0),'actual_nearest_cap_distance_before_mm':[min(all0),float(np.median(all0)),max(all0)],'actual_nearest_cap_distance_after_mm':[min(all1),float(np.median(all1)),max(all1)],'actual_changed_negative_signed_after':neg,'per_object':reports,'note':'nearest support diagnostic for moved native control points; not full evaluated collision or rig test'}
(R/'side-ridge-actual-fit-v261.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items()if k!='per_object'})
