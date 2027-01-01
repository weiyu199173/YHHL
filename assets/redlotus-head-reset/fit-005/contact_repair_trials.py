"""Trial bounded, smooth local separation of opposing orbital sheets.
All coordinates in mm; no reference images, no face deletions."""
import bpy,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-005';bpy.ops.wm.open_mainfile(filepath=str(R/'fit-004/V279-dense-sculpt-editable.blend'))
def coords(m):
 m.calc_loop_triangles();p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);n=np.empty_like(p);m.vertices.foreach_get('normal',n);return p.reshape(-1,3)*1000,n.reshape(-1,3),np.array([q.vertices[:]for q in m.loop_triangles],np.int32)
def window(v,center,inner,outer):
 u=np.clip((outer-abs(v-center))/(outer-inner),0,1);return u*u*(3-2*u)
def offsets(p,n,orb,oral=0):
 x,y,z=p.T; out=np.zeros_like(p)
 w=window(abs(x),30.5,3.7,8)*window(y,14.5,1.8,4.8)*window(z,.5,5.5,11)
 out[:,1]=orb*w*np.tanh(n[:,1]*4)
 # Only internal labial wall, not front vermilion.
 w2=window(abs(x),21,2.8,5)*window(y,-19.1,3.5,4.7)*window(z,-72,1.8,3.5)
 out[:,2]=oral*w2*np.tanh(n[:,2]*4)
 return out
def overlaps(p,t):
 tri=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p],tri,all_triangles=True,epsilon=0)
 pairs=set((i,j) for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j]));del b;return pairs
def classify(p,t,pairs):
 c=np.array([p[t[[i,j]]].mean((0,1))for i,j in pairs]) if pairs else np.zeros((0,3))
 orb=(abs(c[:,0])>12)&(c[:,1]>3)&(abs(c[:,2])<28);oral=(abs(c[:,0])<34)&(c[:,2]>-90)&(c[:,2]<-50)
 return [int(orb.sum()),int(oral.sum()),int((~(orb|oral)).sum())]
def quality(p,q,t):
 a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]];aa,bb,cc=q[t[:,0]],q[t[:,1]],q[t[:,2]]
 n=np.cross(b-a,c-a);nn=np.cross(bb-aa,cc-aa);return int(((n*nn).sum(1)<=0).sum())
sc={s.name.split(' | ')[0]:s for s in bpy.data.scenes}
allrows={}
for label in ['A03','A05']:
 s=sc[label];bpy.context.window.scene=s;bpy.context.view_layer.update();h=next(o for o in s.objects if o.type=='MESH' and len(o.data.vertices)>3000)
 if label=='A03':m=h.data
 else:ob=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh()
 p,n,t=coords(m);baseline=overlaps(p,t);print(label,'baseline',len(baseline),flush=True)
 rows=[]
 for amplitude in [-1.2,-.7,-.35,-.15,.15,.35,.7,1.2]:
  q=p+offsets(p,n,amplitude)
  pairs=overlaps(q,t);r=dict(amp=amplitude,n=len(pairs),new=len(pairs-baseline),regions=classify(q,t,pairs),flips=quality(p,q,t),moved=int((np.linalg.norm(q-p,axis=1)>1e-5).sum()))
  print(label,r,flush=True);rows.append(r)
 allrows[label]=rows
 if label=='A05':ob.to_mesh_clear()
 json.dump(allrows,open(D/'contact-repair-trials.json','w'),indent=2)
