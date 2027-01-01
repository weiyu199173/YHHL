"""Read-only actual V278 cage and V279 dense selected mesh overlap analysis.
Classify intersections by mesh coordinate anatomy, no private source images.
Do not modify or claim repair."""
import bpy,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
R=Path.cwd();D=R/'fit-005'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-004/V279-dense-sculpt-editable.blend'))
sc={s.name.split(' | ')[0]:s for s in bpy.data.scenes}
def get(s,level=None):
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)>3000)
 if level==0:m=h.data;own=False
 else:
  if level is not None:
   mod=next(x for x in h.modifiers if x.type=='SUBSURF');mod.levels=mod.render_levels=level;bpy.context.view_layer.update()
  ob=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();own=True
 m.calc_loop_triangles();p=np.array([v.co[:]for v in m.vertices])*1000;t=np.array([q.vertices[:]for q in m.loop_triangles]);n=np.array([v.normal[:]for v in m.vertices])
 if own:ob.to_mesh_clear()
 return p,t,n
def classify(q):
 x,y,z=q;ax=abs(x)
 if 12<ax<50 and y>3 and abs(z)<28:return ('L'if x>0 else'R')+'_posterior_orbit'
 if 12<ax<50 and y<=3 and abs(z)<24:return ('L'if x>0 else'R')+'_anterior_eye'
 if ax<34 and -90<z<-50:return 'oral'
 if z<-125:return 'neck'
 return 'other'
def audit(label,p,t,n):
 tri=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p],tri,all_triangles=True,epsilon=0)
 pairs=[]
 for i,j in b.overlap(b):
  if i<j and not set(tri[i]).intersection(tri[j]):pairs.append((i,j))
 regions=defaultdict(list);verts=defaultdict(set)
 for i,j in pairs:
  a=p[t[[i,j]]].reshape(-1,3);c=a.mean(0);k=classify(c)
  # distance between triangle centroids and angle of actual normals,
  # a useful diagnostic but not exact collision penetration depth.
  c0=p[t[i]].mean(0);c1=p[t[j]].mean(0)
  nn0=np.cross(p[t[i,1]]-p[t[i,0]],p[t[i,2]]-p[t[i,0]]);nn1=np.cross(p[t[j,1]]-p[t[j,0]],p[t[j,2]]-p[t[j,0]])
  dot=float(nn0@nn1/max(np.linalg.norm(nn0)*np.linalg.norm(nn1),1e-12));regions[k].append((c,float(np.linalg.norm(c0-c1)),dot));verts[k].update(t[i]);verts[k].update(t[j])
 out={}
 for k,ls in regions.items():
  c=np.array([x[0]for x in ls]);dd=np.array([x[1]for x in ls]);nd=np.array([x[2]for x in ls])
  out[k]={'pairs':len(ls),'affected_vertices_n':len(verts[k]),'bbox_mm':[c.min(0).tolist(),c.max(0).tolist()],'centroid_distance_median_mm':float(np.median(dd)),'triangle_normal_dot_median':float(np.median(nd)),'opposite_normal_dot_lt_neg05':int((nd<-.5).sum())}
 res={'label':label,'vertices':len(p),'triangles':len(t),'pairs':len(pairs),'regions':out}
 print(json.dumps(res),flush=True);del b;gc.collect();return res
report=[]
for label,scene,level in [('A03_base',sc['A03'],0),('A03_subdiv2',sc['A03'],2),('A05_actual_dense_sculpt',sc['A05'],None)]:
 p,t,n=get(scene,level);report.append(audit(label,p,t,n))
json.dump({'purpose':'read-only disjoint actual source intersection region analysis; no repair performed','results':report},open(D/'existing-overlap-regions-initial.json','w'),indent=2)
