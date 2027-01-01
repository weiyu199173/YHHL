"""Reversible compromise between TWO new high-density sculpt trials, not
the old rejected head/morph stack. Half strength of verified soft neutral
seam preserves overall V278 silhouette while moderating regional strain."""
import numpy as np,json
from pathlib import Path
D=Path('fit-004');d=np.load(D/'dense-source-geometry-local.npz');P=d['vertices'];T=d['triangles'];E=d['edges']
A=np.load(D/'soft_anatomy-dense-sculpt.npz')['vertices'].astype(np.float64);B=np.load(D/'soft_neutral_seam-dense-sculpt.npz')['vertices'].astype(np.float64)
alpha=.55;Q=(A+(B-A)*alpha)*1000
a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);b=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]])
aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);dot=(a*b).sum(1)/np.maximum(aa*bb,1e-12)
e=np.linalg.norm(Q[E[:,1]]-Q[E[:,0]],axis=1)/np.maximum(np.linalg.norm(P[E[:,1]]-P[E[:,0]],axis=1),1e-12);disp=np.linalg.norm(Q-P,axis=1)
out={'name':'soft_balanced','base':'direct high-density soft anatomy','second':'corrected continuous neutral seam','blend_alpha':alpha,'triangle_count':len(T),'vertices':len(P),'affected_vertices_over_.015mm':int((disp>.015).sum()),'max_displacement_mm':float(disp.max()),'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles':int((bb<1e-9).sum()),'edge_stretch_percentiles':{str(k):float(np.percentile(e,k))for k in [0,1,5,50,95,99,100]},'neck_exact':bool(np.array_equal((Q[P[:,2]<-125]/1000).astype(np.float32),(P[P[:,2]<-125]/1000).astype(np.float32)))}
np.savez_compressed(D/'soft_balanced-dense-sculpt.npz',vertices=(Q/1000).astype(np.float32))
json.dump(out,open(D/'soft-balanced-selection-metrics.json','w'),indent=2);print(json.dumps(out,indent=2))
