import bpy,numpy as np,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-006';bpy.ops.wm.open_mainfile(filepath=str(D/'neutral-source-001/neutral-head-bases-independent-scenes.blend'))
def audit(p,t):
 tt=t.tolist();b=BVHTree.FromPolygons([Vector(v)for v in p*1000],tt,all_triangles=True)
 pairs=set((i,j)for i,j in b.overlap(b)if i<j and not set(tt[i]).intersection(tt[j]));del b;return pairs
def evgeom(h):
 bpy.context.view_layer.update();e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();p=np.array([v.co[:]for v in m.vertices],np.float32);t=np.array([q.vertices[:]for q in m.loop_triangles],np.int32);e.to_mesh_clear();return p,t
report={}
selected={}
for s in bpy.data.scenes:
 if not s.name.startswith(('B_animation','C_sculpt')):continue
 bpy.context.window.scene=s;bpy.context.view_layer.update();key=s.name[0];h=next(o for o in s.objects if 'neutral head subset'in o.name)
 g=np.load(D/f'{key}-source-geometry.npz');p=g['p'];t=g['t'];h.data.vertices.foreach_set('co',p.astype(np.float32).ravel());h.data.update();pp,tt=evgeom(h);base0=audit(p,t);base2=audit(pp,tt)
 report[key]=[]
 for a in [.55,.8,1.0]:
  q=np.load(D/f'{key}-candidate-{a:.2f}.npz')['vertices'];b=audit(q,t)
  h.data.vertices.foreach_set('co',q.astype(np.float32).ravel());h.data.update();qq,tt1=evgeom(h);b2=audit(qq,tt1)
  rep=dict(alpha=a,base_source_pairs=len(base0),base_pairs=len(b),base_new_pairs=len(b-base0),subdiv_source_pairs=len(base2),subdiv_pairs=len(b2),subdiv_new_pairs_fixed_indices=len(b2-base2),subdiv_same_triangulation=bool(np.array_equal(tt,tt1)),max_move_mm=float(np.linalg.norm(q-p,axis=1).max()*1000))
  
  for stage,arr,tri,pairs in [("base",q,t,b-base0),("subdiv2",qq,tt1,b2-base2)]:
   if pairs:
    c=np.array([arr[tri[[i,j]]].mean((0,1)) for i,j in pairs])*1000
    rep[stage+"_new_centroid_bbox_mm"]=[c.min(0).tolist(),c.max(0).tolist()]
    print(key,stage,a,"NEW",c.round(2).tolist(),flush=True)
  print(key,rep,flush=True);report[key].append(rep)
  if len(b)<=len(base0) and len(b2)<=len(base2) and len(b-base0)==0 and (np.array_equal(tt,tt1) and not len(b2-base2) or len(b2)==0):
   selected[key]=a
 h.data.vertices.foreach_set('co',p.astype(np.float32).ravel());h.data.update()
json.dump({'audit':report,'selected':selected},open(D/'V281-geometry-trials.json','w'),indent=2)
