"""High-density direct alternative: preserve realistic eyeball size and
surface contact, but extend anatomical canthal folds and align neutral
mouth seam curvature by moving both lips together (not just painting a
boundary). All paths are derived from actual source ray samples. No target
pixels, no old face. Preserve original sculpt trials and source."""
import numpy as np,json
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from pathlib import Path
D=Path('fit-004');d=np.load(D/'dense-source-geometry-local.npz');P=d['vertices'];N=d['normals'];E=d['edges'];T=d['triangles'];x,y,z=P.T
eyes=json.load(open(D/'dense-source-probe.json'))['independent_eyes']
def smooth(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return u*u*(3-2*u)
def G(t,s):return np.exp(-.5*(t/s)**2)
fd=d['front_depth'].copy();fd[~np.isfinite(fd)]=80
depth=RegularGridInterpolator((d['front_z'],d['front_x']),fd,bounds_error=False,fill_value=-120)(np.c_[z,x])
vis=(1-smooth(.45,1.8,y-depth))*smooth(.02,.4,-N[:,1])
def curves(xa,za,m):
 rows=[]
 for i,t in enumerate(xa):
  u=za[m[:,i]>0]
  if len(u):rows.append((t,u.min(),u.max()))
 a=np.array(rows);return a[:,0],gaussian_filter1d(a[:,1],1.4),gaussian_filter1d(a[:,2],1.4)
mx,lo,hi=curves(d['mouth_x'],d['mouth_z'],d['mouth_depth']>0);center=np.interp(x,mx,(lo+hi)/2)
def alter(name,center_down,corner_up,outer,inner,basis='defined'):
 q=np.load(D/(basis+'-dense-sculpt.npz'))['vertices'].astype(np.float64)*1000
 ax=abs(x);dz=z-center
 # One smooth vertical displacement of BOTH lips around measured seam.
 # Middle of seam moves very slightly down, corners lift naturally; fade
 # across surrounding lip tissue, avoid dragging nose or chin.
 lipgate=(1-smooth(20,30,ax))*(1-smooth(5.0,14.,abs(dz)))*(1-smooth(-22,-9,y))
 delta=(-center_down*G(x,10.0)+corner_up*G(ax-19.0,5.0))*lipgate
 q[:,2]+=delta
 for o in eyes:
  c=np.array(o['center_mm']);rad=max(o['radii_mm']);side=np.sign(c[0]);sel=abs(d['eye_x']-c[0])<16.5
  xx,low,high=curves(d['eye_x'][sel],d['eye_z'],d['eye_visible'][:,sel])
  r=np.linalg.norm(P-c,axis=1);lock=smooth(rad+.62,rad+1.35,r)
  # Actual endpoint beyond visible sclera; real subtle fold on anterior
  # skin, not an artificially enlarged eyeball aperture or painted eyeliner.
  amt=0
  for inward,strength in [(False,outer),(True,inner)]:
   sign=(-side if inward else side);i=-1 if sign>0 else 0;endx=xx[i];endz=.5*(low[i]+high[i])
   dx=sign*(x-endx);curve=endz+(.28 if not inward else -.08)*dx
   w=smooth(.35,.95,dx)*(1-smooth(2.4,4.3,dx))*vis*lock*(1-smooth(-4,1,y))
   amt+=-strength*w*G(z-curve,.68)
  q+=amt[:,None]*N
  # Measured contact shell remains exactly unchanged; never move deep eye.
  near=(r<rad+.72)&(P[:,1]<c[1]+2);q[near]=P[near]
 # Direct mesh quality measured before actual BVH scan.
 a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
 b=np.cross(q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]])
 aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);dot=(a*b).sum(1)/np.maximum(aa*bb,1e-12)
 er=np.linalg.norm(q[E[:,1]]-q[E[:,0]],axis=1)/np.maximum(np.linalg.norm(P[E[:,1]]-P[E[:,0]],axis=1),1e-12)
 shift=np.linalg.norm(q-P,axis=1)
 result={'name':name,'basis':basis,'neutral_mouth_center_down_mm':center_down,'corner_up_mm':corner_up,'outer_fold_max_mm':outer,'inner_fold_max_mm':inner,'affected_vertices_over_.015mm':int((shift>.015).sum()),'max_displacement_mm':float(shift.max()),'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles':int((bb<1e-9).sum()),'edge_stretch_percentiles':{str(k):float(np.percentile(er,k))for k in [0,1,5,50,95,99,100]},'neck_exact':bool(np.array_equal((q[P[:,2]<-125]/1000).astype(np.float32),(P[P[:,2]<-125]/1000).astype(np.float32)))}
 np.savez_compressed(D/(name+'-dense-sculpt.npz'),vertices=(q/1000).astype(np.float32));print(json.dumps(result),flush=True);return result
out=[alter('defined_neutral_seam',.85,.48,.25,.13),alter('defined_reference_curve',1.20,.68,.36,.20),alter('soft_neutral_seam',.85,.48,.25,.13,'soft_anatomy'),alter('soft_reference_curve',1.20,.68,.36,.20,'soft_anatomy')]
json.dump({'basis':'defined direct sculpt with independent real neutral mouth/canthal continuation','trials':out},open(D/'direct-contour-alternative-audit.json','w'),indent=2)
