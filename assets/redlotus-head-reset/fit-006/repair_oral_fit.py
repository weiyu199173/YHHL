"""Preserve the source's existing fragile internal oral wall as a rigid
translation across the actual problematic area while permitting exterior fit.
No claim of repairing pre-existing oral self intersections."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-006';bpy.ops.wm.open_mainfile(filepath=str(D/'neutral-source-001/neutral-head-bases-independent-scenes.blend'))
def overlaps(p,t):
 tt=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p*1000],tt,all_triangles=True)
 return set((i,j)for i,j in b.overlap(b)if i<j and not set(tt[i]).intersection(tt[j]))
def ev(h):
 bpy.context.view_layer.update();e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();v=np.array([x.co[:] for x in m.vertices]);t=np.array([x.vertices[:]for x in m.loop_triangles]);e.to_mesh_clear();return v,t
def smooth(q,lo,hi):
 u=np.clip((q-lo)/(hi-lo),0,1);return u*u*(3-2*u)
data={}
for s in bpy.data.scenes:
 if not s.name.startswith(('B_animation','C_sculpt')):continue
 bpy.context.window.scene=s;key=s.name[0];h=next(o for o in s.objects if 'neutral head subset'in o.name)
 g=np.load(D/f'{key}-source-geometry.npz');p=g['p'];t=g['t'];v,t2=ev(h);b=overlaps(p,t);b2=overlaps(v,t2)
 for label,arr,tri,pp in [('base',p,t,b),('subdiv2',v,t2,b2)]:
  c=np.array([arr[tri[[i,j]]].mean((0,1))for i,j in pp])*1000;mm=c[(abs(c[:,0])<35)&(c[:,2]<-50)&(c[:,2]>-100)]
  print(key,label,'oral original',len(mm),mm.min(0).round(2),mm.max(0).round(2),flush=True)
 data[key]=[]
 for alpha in [.8,.55]:
  q=np.load(D/f'{key}-candidate-{alpha:.2f}.npz')['vertices'];d=q-p;x,y,z=(p*1000).T
  # All internal oral collision triangles are enclosed in the flat part of
  # the window, along with neighboring control points influencing subdiv2.
  for yi in [-32,-37,-42]:
   w=smooth(y,yi-10,yi)*smooth(z,-100,-89)*(1-smooth(z,-59,-48))*(1-smooth(abs(x),30,45))
   shell=(abs(x)<25)&(y>yi)&(z>-88)&(z<-58)
   # Source lip base translated jointly with oral wall, not deformed.
   shift=np.median(d[shell],axis=0);shift[0]=0
   qq=q*(1-w[:,None])+(p+shift)*w[:,None]
   # Preserve projection at exterior except near transition. Test whole mesh.
   bb=overlaps(qq,t);h.data.vertices.foreach_set('co',qq.astype(np.float32).ravel());h.data.update();vv,tt=ev(h);bb2=overlaps(vv,tt)
   rep=dict(alpha=alpha,safe_gate_y_mm=yi,base=len(bb),base_source=len(b),base_new=len(bb-b),subdiv2=len(bb2),subdiv2_source=len(b2),subdiv2_new=len(bb2-b2),max_move_mm=float(np.linalg.norm(qq-p,axis=1).max()*1000))
   data[key].append(rep);print(key,rep,flush=True)
   if not len(bb-b) and not len(bb2-b2) and len(bb)<=len(b) and len(bb2)<=len(b2):
    np.savez_compressed(D/f'{key}-candidate-safe.npz',vertices=qq,source=p);rep['selected']=True;break
  if data[key][-1].get('selected'):break
 h.data.vertices.foreach_set('co',p.astype(np.float32).ravel());h.data.update()
json.dump(data,open(D/'V281-oral-preservation-trials.json','w'),indent=2)
