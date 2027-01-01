import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'));dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['Continuous organic body and flexible suit']
def bvh(o):
 ev=o.evaluated_get(dg);me=ev.to_mesh();p=[o.matrix_world@v.co for v in me.vertices];pol=[tuple(x.vertices)for x in me.polygons];b=BVHTree.FromPolygons(p,pol);ev.to_mesh_clear();return b
bs=bvh(body);out={}
for k in ('L','R'):
 o=bpy.data.objects[f'V249 {k} actual lower mucosal edge'];s=o.data.splines[0]
 P=[o.matrix_world@Vector(p.co[:3]) for p in s.points]if s.type!='BEZIER'else[o.matrix_world@p.co for p in s.bezier_points];a=np.array(P);eye=bvh(bpy.data.objects[f'V244 native isolated {k} outer cornea'])
 out[k]={'actual_world_bounds_mm':(1000*np.array([a.min(0),a.max(0)])).tolist(),'actual_length_mm':float(np.linalg.norm(np.diff(a,axis=0),axis=1).sum()*1000),'point_count':len(P),'spline_type':s.type,'sample_world_positions_and_surface_normals':[]}
 for i in range(0,len(P),max(1,len(P)//12)):
  p=P[i];hit,n,_,d=bs.find_nearest(p);eh,en,_,ed=eye.find_nearest(p)
  out[k]['sample_world_positions_and_surface_normals'].append({'index':i,'world_mm':list(1000*p),'body_signed_distance_mm':float((p-hit).dot(n)*1000),'body_normal':list(n),'cornea_signed_distance_mm':float((p-eh).dot(en)*1000)})
(R/'lower-lash-root-inventory-v274.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
