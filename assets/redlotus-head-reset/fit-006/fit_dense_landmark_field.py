"""Multi-image inference-driven, regularized elastic correction to two
independent CC0 source cages. No raw private target coordinates emitted to
public outputs. Depth is weakly estimated, not 3D scan truth."""
import numpy as np,json
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.special import expit
from pathlib import Path
D=Path(__file__).resolve().parent
def shape(name):
 a=np.load(D/(name+'-landmarks-private.npz'));p=a['points'];r=a['pose'][:3,:3];p=p*np.array([1,-1,-1]);p=p@r;mid=p[[468,473]].mean(0);p=(p-mid)*64.5/np.linalg.norm(p[468]-p[473]);return p[:,[0,2,1]]*np.array([1,-1,1])
# 3 reference detections, target side rejected for depth/scale because near-side
# pose is ambiguous and inferred eye span disagrees with frontal geometry.
f=shape('front-face-crop');u=shape('上身细节');side=shape('side-face-crop')
canonical=np.array([[float(x)for x in l.split()[1:]]for l in (D/'canonical_face_model.obj').read_text().splitlines()if l.startswith('v ')])
assert canonical.shape==(468,3)
pair=cKDTree(canonical).query(canonical*[-1,1,1])[1]
# Symmetry uses canonical index pairing; no private image pixels stored.
def sym(p):
 q=p[:468].copy();return .5*(q+q[pair]*[-1,1,1])
target=sym((f+u)/2)
# 2D and weak relative depth, avoid heavy geometry from conflicting render projections.
# Exclude face oval at upper hairline, far silhouette, interior lips or eye pupils.
outer_eye=[33,133,159,145,160,144,158,153,263,362,386,374,385,380,387,373]
lip=[61,291,0,17,37,267,39,269,40,270,185,409,91,321,84,314,181,405,146,375,78,308,13,14]
nose=[1,2,4,5,6,19,94,97,326,98,327,129,358,168,195,197,122,351,64,294]
jaw=[152,148,377,176,400,149,378,150,379,169,394,172,397,136,365,58,288,132,361]
brow=[70,63,105,66,107,336,296,334,293,300]
cheek=[50,101,205,187,123,116,117,118,119,120,100,126,142,36,203,207,36,280,330,425,411,352,345,346,347,348,349,329,355,371]
regions={'eye':outer_eye,'lip':lip,'nose':nose,'jaw':jaw,'brow':brow,'cheek':cheek}
ids=np.array(sorted(set(sum(regions.values(),[]))));metrics={}
def summary(d):return {'median_mm':float(np.median(d)),'p90_mm':float(np.percentile(d,90))}
for key in ['B','C']:
 src=sym(shape(key+'-baseline-front'));q3=sym(shape(key+'-baseline-three-quarter'))
 g=np.load(D/f'{key}-source-geometry.npz');p=g['p']*1000;t=g['t'];edges=g['edges'];ray=np.load(D/f'{key}-ray-landmarks-private.npz');hit=ray['hits'][:468]*1000;valid=ray['ok'][:468]
 # Only anterior physical surface; for eyelids avoid ray into deep eye socket.
 valid&=(hit[:,1]<25)&(hit[:,2]>-127)
 # Mirror left/right source actual points to ensure anatomically balanced fitting.
 valid&=valid[pair]
 hit=.5*(hit+hit[pair]*[-1,1,1]);valid&=(np.abs(hit[:,0])<82)
 inds=ids[valid[ids]]
 d=target-src
 d[:,0]=np.clip(d[:,0],-5.5,5.5)
 d[:,2]=np.clip(d[:,2],-10,10)
 d[:,1]=np.clip(d[:,1]*.35,-3.5,3.5)
 # Inferred depth uncertainty from two frontal renderings; mild displacement
 # for landmarks that disagree in depth. Preserve brow/eye center and head.
 err=np.linalg.norm(sym(f)-sym(u),axis=1)
 weights=np.clip(1/(1+err/9),.25,1)
 for j in outer_eye:weights[j]*=.8
 for j in jaw:weights[j]*=.45
 for j in [13,14,78,308]:weights[j]*=.45
 # Avoid source ray through the eye opening / narrow mouth slit.
 for j in outer_eye:
  if hit[j,1]>-2:valid[j]=False
 inds=ids[valid[ids]]
 P=hit[inds];Y=d[inds];ww=weights[inds];scale=np.array([1,1.25,1.])
 # Kernel regression approximates surface displacement globally, with leverage
 # bounded by a ridge prior; add fixed anchors around skull and lower neck.
 anchor=np.array([[x,y,z]for x in [-55,0,55]for y,z in [(35,60),(70,0),(50,-70),(0,-137)]])
 X=np.vstack([P,anchor]);YY=np.vstack([Y,np.zeros((len(anchor),3))]);w=np.r_[ww,np.full(len(anchor),3.)]
 sig=16.;K=np.exp(-.5*(cdist(X*scale,X*scale)/sig)**2)
 coeff=np.linalg.solve(K+np.diag(.16/w),YY)
 def field(v):
  delta=np.exp(-.5*(cdist(v*scale,X*scale)/sig)**2)@coeff
  # Fixed posterior skull/neck and gradual gate onto valid face.
  gate=expit((20-v[:,1])/8)*expit((v[:,2]+126)/5)
  delta*=gate[:,None]
  # Posterior eye sockets are untouched; anterior shell can subtly change.
  return delta
 raw=field(p)
 # Eye shell contact: keep the original radial offset of near-eye source vertices
 # relative to original actual spherical eye centers. Eye meshes stay fixed.
 centers=np.array([[-32.289,0,0],[32.289,0,0]]) if key=='B'else np.array([[-32.14,0,0],[32.14,0,0]])
 eye_dist=np.min(np.linalg.norm(p[:,None,:]-centers[None,:,:],axis=2),axis=1)
 for alpha in [.55,.8,1.0]:
  Q=p+alpha*raw
  for c in centers:
   rr=np.linalg.norm(p-c,axis=1);rn=np.linalg.norm(Q-c,axis=1)
   weye=np.exp(-.5*((rr-12)/2.4)**2)*expit((-p[:,1]-1)/1.5)*(p[:,1]<1)
   Q+=weye[:,None]*((rr-rn)/np.maximum(rn,1e-8))[:,None]*(Q-c)
  # no outer neck or posterior orbit drift at all
  fixed=(p[:,2]<-128)|((abs(p[:,0])>12)&(abs(p[:,0])<50)&(p[:,1]>8)&(abs(p[:,2])<24))|(p[:,1]>45)
  Q[fixed]=p[fixed]
  before=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);after=np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]])
  ratio=np.linalg.norm(Q[edges[:,1]]-Q[edges[:,0]],axis=1)/np.maximum(np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1),1e-8)
  bad=int(((before*after).sum(1)<=0).sum())
  np.savez_compressed(D/f'{key}-candidate-{alpha:.2f}.npz',vertices=Q/1000,source=p/1000)
  pred=field(P)*alpha
  rep=dict(alpha=alpha,n_anchors=len(inds),source_anchors_error=summary(np.linalg.norm(Y,axis=1)),estimated_postfit_anchor_residual=summary(np.linalg.norm(Y-pred,axis=1)),max_move_mm=float(np.linalg.norm(Q-p,axis=1).max()),flips=bad,edge_p1_p99=np.percentile(ratio,[1,99]).tolist(),edge_min_max=[float(ratio.min()),float(ratio.max())])
  print(key,rep,flush=True);metrics.setdefault(key,[]).append(rep)
out={'method':'two independently detected frontal concept views, canonical symmetry, physical source ray anchors, regularized elastic RBF cage fit, conservative depth; side inferred scale rejected but side reference used visually','model_points_per_detection':478,'front_upper_disagreement_468':summary(np.linalg.norm(f[:468]-u[:468],axis=1)),'front_side_disagreement_468':summary(np.linalg.norm(f[:468]-side[:468],axis=1)),'candidates':metrics,'synthetic_profile_detection_count':0}
json.dump(out,open(D/'V281-inference-fit-metrics.json','w'),indent=2)
