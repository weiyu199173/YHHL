import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v275.blend'));char=bpy.data.collections['RED LOTUS • editable character'];dg=bpy.context.evaluated_depsgraph_get();body=bpy.data.objects['Continuous organic body and flexible suit'];ev=body.evaluated_get(dg);me=ev.to_mesh();tree=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear()
res=[]
for o in char.all_objects:
 if not o.name.startswith('V267 natural groomed brow'):continue
 row={'name':o.name,'type':o.type,'material_names':[x.name for x in o.data.materials],'source_vertices':len(o.data.vertices)if o.type=='MESH'else None}
 if o.type=='CURVE':
  rec=[]
  for i,s in enumerate(o.data.splines):
   pp=s.bezier_points if s.type=='BEZIER'else s.points;v=[o.matrix_world@Vector(p.co[:3])for p in pp];q=np.asarray(v);root=Vector(v[0]);hp,n,_,d=tree.find_nearest(root);rec.append({'spline':i,'points':len(v),'root_mm':list(1000*root),'end_mm':(q[-1]*1000).tolist(),'actual_length_mm':float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()*1000),'root_signed_distance_mm':float((root-hp).dot(n)*1000),'root_radius':float(pp[0].radius),'tip_radius':float(pp[-1].radius),'material_index':s.material_index})
  roots=np.array([x['root_mm']for x in rec]);row.update({'bevel_depth_mm':o.data.bevel_depth*1000,'splines':len(rec),'points':sum(x['points']for x in rec),'actual_root_bounds_mm':[roots.min(0).tolist(),roots.max(0).tolist()],'records':rec})
 res.append(row)
(R/'brow-inventory-v275.json').write_text(json.dumps(res,indent=2));print([(r['name'],r['type'],r.get('splines'),r.get('actual_root_bounds_mm'))for r in res])
