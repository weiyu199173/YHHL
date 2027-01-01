import bpy,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-005';bpy.ops.wm.open_mainfile(filepath=str(R/'fit-004/V279-dense-sculpt-editable.blend'))
def audit(p,t):
 tri=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p],tri,all_triangles=True)
 pairs=[(i,j)for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j])]
 ct=np.array([p[t[[i,j]]].mean((0,1))for i,j in pairs]).reshape(-1,3);orb=(abs(ct[:,0])>12)&(ct[:,1]>3)&(abs(ct[:,2])<28);oral=(abs(ct[:,0])<34)&(ct[:,2]>-90)&(ct[:,2]<-50)
 area=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)/2
 return dict(pairs=len(pairs),orbit=int(orb.sum()),oral=int(oral.sum()),other=int((~(orb|oral)).sum()),min_triangle_area_mm2=float(area.min()),degenerate=int((area<1e-9).sum()))
def coords(m):
 m.calc_loop_triangles();p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);return p.reshape(-1,3)*1000,np.array([q.vertices[:]for q in m.loop_triangles],np.int32)
sc=next(s for s in bpy.data.scenes if s.name.startswith('A03 |'));bpy.context.window.scene=sc;bpy.context.view_layer.update();h=next(o for o in sc.objects if o.type=='MESH' and len(o.data.vertices)>3000)
sub=next(x for x in h.modifiers if x.type=='SUBSURF');sub.levels=2
out={}
for key in ['A03','A05']:
 d=np.load(D/(key+'-probe.npz'));t=d['t'];p=d['p']
 for f in sorted(D.glob(key+'-t*-d*.npy')):
  q=np.load(f);a=audit(q,t)
  if key=='A03':
   h.data.vertices.foreach_set('co',(q/1000).astype(np.float32).ravel());h.data.update();bpy.context.view_layer.update();e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();pp,tt=coords(m);a['subdiv2']=audit(pp,tt);e.to_mesh_clear()
  out[f.stem]=a;print(f.stem,a,flush=True)
  json.dump(out,open(D/'harmonic-BVH-trials.json','w'),indent=2)
