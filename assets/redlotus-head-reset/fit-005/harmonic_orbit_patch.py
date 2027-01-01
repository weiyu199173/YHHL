"""Repair the source's folded posterior orbital wall by disk parameterization.
Retain every existing vertex, triangle, boundary ring and UV; replace only
 interior positions of a connected topological disk behind each eye.
Requires numpy/scipy; inputs are exported actual mesh arrays in mm."""
import numpy as np, json
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from pathlib import Path
D=Path(__file__).resolve().parent
def getdisk(p,t,side,threshold):
 edges=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[0,2]])),axis=1),axis=0)
 x,y,z=p.T;s=(x*side>15)&(x*side<48)&(abs(z)<20)&(y>threshold)&(y<21)
 ee=edges[s[edges].all(1)]
 adj=coo_matrix((np.ones(len(ee)*2),(np.r_[ee[:,0],ee[:,1]],np.r_[ee[:,1],ee[:,0]])),shape=(len(p),len(p))).tocsr()
 _,lab=connected_components(adj,directed=False);seed=np.argmin(np.linalg.norm(p-[side*30,14.55,0],axis=1));vs=(lab==lab[seed]);ft=t[vs[t].all(1)]
 e,c=np.unique(np.sort(np.vstack((ft[:,[0,1]],ft[:,[1,2]],ft[:,[0,2]])),axis=1),axis=0,return_counts=True);ring=e[c==1];uv=np.unique(ring);verts=np.unique(ft);assert len(verts)-len(e)+len(ft)==1
 nei={int(i):[]for i in uv}
 for i,j in ring:nei[i].append(j);nei[j].append(i)
 assert all(len(q)==2 for q in nei.values())
 loop=[int(uv[0])]
 while True:
  nxt=next(q for q in nei[loop[-1]] if len(loop)<2 or q!=loop[-2])
  if nxt==loop[0]:break
  loop.append(int(nxt))
 assert len(loop)==len(uv)
 loop=np.array(loop)
 internal=np.setdiff1d(verts,loop);idx={v:i for i,v in enumerate(verts)}
 l=np.array([[idx[i],idx[j]]for i,j in e]);adj=coo_matrix((np.ones(len(e)*2),(np.r_[l[:,0],l[:,1]],np.r_[l[:,1],l[:,0]])),shape=(len(verts),len(verts))).tocsr()
 L=diags(np.asarray(adj.sum(1)).ravel())-adj;ii=np.array([idx[i]for i in internal]);bb=np.array([idx[i]for i in loop])
 lengths=np.linalg.norm(np.roll(p[loop],-1,axis=0)-p[loop],axis=1);theta=np.r_[0,np.cumsum(lengths[:-1])]/lengths.sum()*2*np.pi
 circle=np.column_stack([np.cos(theta),np.sin(theta)])
 h=spsolve(L[ii][:,ii],-L[ii][:,bb]@np.column_stack([p[loop],circle]))
 return internal,h,loop,ft
def candidate(p,t,threshold,depth):
 q=p.copy();info=[]
 for side in [1,-1]:
  internal,h,loop,ft=getdisk(p,t,side,threshold)
  q[internal]=h[:,:3];r2=np.sum(h[:,3:]**2,axis=1);q[internal,1]+=depth*(1-r2)**2
  a,b,c=q[ft[:,0]],q[ft[:,1]],q[ft[:,2]]
  nn=np.cross(b-a,c-a);sign=np.sign(np.median(nn[:,1]));pflip=int((nn[:,1]*sign<=0).sum())
  info.append(dict(side=side,interior=len(internal),boundary=len(loop),faces=len(ft),projected_orientation_inconsistent=pflip,min_area_mm2=float(np.linalg.norm(nn,axis=1).min()/2),max_displacement_mm=float(np.linalg.norm(q[internal]-p[internal],axis=1).max()),new_y_range=[float(q[internal,1].min()),float(q[internal,1].max())]))
 return q,info
if __name__=='__main__':
 report={}
 for key in ['A03','A05']:
  d=np.load(D/(key+'-probe.npz'));p,t=d['p'],d['t']
  report[key]={}
  for threshold in [11,12,12.5,13]:
   for depth in [1.5,2.5,3.5]:
    try:q,info=candidate(p,t,threshold,depth)
    except Exception as e:print(key,threshold,depth,type(e).__name__,flush=True);continue
    name=f'{key}-t{threshold}-d{depth}';np.save(D/(name+'.npy'),q)
    report[key][name]=info;print(name,info,flush=True)
 json.dump(report,open(D/'harmonic-patch-trials.json','w'),indent=2)
