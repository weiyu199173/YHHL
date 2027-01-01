import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from collections import Counter
for key in ['A03','A05']:
 d=np.load('fit-005/'+key+'-probe.npz');p,t,n,pairs=[d[k]for k in ['p','t','n','pairs']]
 edges=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[0,2]])),axis=1),axis=0)
 x,y,z=p.T
 for side in [1,-1]:
  for threshold in [9,10,11,12,12.5,13,13.5]:
   s=(x*side>15)&(x*side<48)&(abs(z)<20)&(y>threshold)&(y<21)
   ee=edges[s[edges].all(1)];adj=coo_matrix((np.ones(len(ee)*2),(np.r_[ee[:,0],ee[:,1]],np.r_[ee[:,1],ee[:,0]])),shape=(len(p),len(p))).tocsr()
   _,lab=connected_components(adj,directed=False);seed=np.argmin(np.linalg.norm(p-[side*30,14.55,0],axis=1));vs=(lab==lab[seed]);ft=t[vs[t].all(1)]
   e,c=np.unique(np.sort(np.vstack((ft[:,[0,1]],ft[:,[1,2]],ft[:,[0,2]])),axis=1),axis=0,return_counts=True)
   ring=e[c==1];uv=np.unique(ring);cnt=Counter(ring.ravel());V=len(np.unique(ft));E=len(e);F=len(ft)
   print(key,side,threshold,'v/f',V,F,'Euler',V-E+F,'boundary',len(uv),'degree',Counter(cnt.values()),'bounds',p[uv].min(0).round(2),p[uv].max(0).round(2),'x,z radial',np.percentile(np.linalg.norm(p[uv][:,[0,2]]-[side*30,0],axis=1),[0,50,100]).round(2))
