"""Direct high-resolution GEOMETRY sculpt, not coarse-cage morph. Source:
actual Blender level-3 interpolated A03 mesh. Determine lid/vermillion
curves from real source ray samples; sculpt signed normal displacement in
mm with smooth local falloffs and radial eye protection. No private pixels,
no painted wrinkles/texture, no previous rejected face."""
import numpy as np,json
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from pathlib import Path
D=Path('fit-004');d=np.load(D/'dense-source-geometry-local.npz')
P=d['vertices'];N=d['normals'];E=d['edges'];T=d['triangles'];x,y,z=P.T
eyes=json.load(open(D/'dense-source-probe.json'))['independent_eyes']
def smooth(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return u*u*(3-2*u)
def G(t,s):return np.exp(-.5*(t/s)**2)
# Approximate visible skin mask using the real source BVH front depth.
fd=d['front_depth'].copy();fd[~np.isfinite(fd)]=80
depth=RegularGridInterpolator((d['front_z'],d['front_x']),fd,bounds_error=False,fill_value=-120)(np.c_[z,x])
# Normal direction support excludes back of mesh; local anatomical masks
# below further exclude inner orbit and oral cavity.
visible=(1-smooth(.45,1.9,y-depth))*smooth(.05,.45,-N[:,1])
def contig_curves(xa,za,visible,cx=None):
 rows=[]
 for i,xx in enumerate(xa):
  if cx is not None and abs(xx-cx)>16:continue
  q=za[visible[:,i]>0]
  if len(q)>0:rows.append([xx,q.min(),q.max()])
 a=np.array(rows)
 return a[:,0],gaussian_filter1d(a[:,1],1.4,mode='nearest'),gaussian_filter1d(a[:,2],1.4,mode='nearest')
eye_curves=[]
for o in eyes:
 c=np.array(o['center_mm']);ex,lo,hi=contig_curves(d['eye_x'],d['eye_z'],d['eye_visible'],c[0])
 eye_curves.append((c,np.array(o['radii_mm']),ex,lo,hi))
mx,ml,mh=contig_curves(d['mouth_x'],d['mouth_z'],d['mouth_depth']>0)
seam=(ml+mh)/2;mid=np.interp(x,mx,seam);lo0=np.interp(x,mx,ml);hi0=np.interp(x,mx,mh)
qz=z-mid
def sculpt(config):
 amp=np.zeros(len(P));regions={}
 def put(name,a):
  nonlocal amp
  amp+=a;regions[name]=int((abs(a)>.015).sum())
 # Each actual visible eyelid fold follows measured upper aperture instead
 # of an invented fixed path. Fold is lower amplitude near inner/outer ends.
 for c,rad,xx,lo,hi in eye_curves:
  dx=x-c[0];signe=np.sign(c[0]);half=(xx.max()-xx.min())/2;center=(xx.max()+xx.min())/2
  u=np.abs((x-center)/(half+1e-6));side=(x-center)*signe/(half+1e-6)
  zh=np.interp(x,xx,hi);zl=np.interp(x,xx,lo)
  # Larger lateral portion, naturally tapered near both actual canthi.
  span=(1-smooth(.68,1.02,u))
  arch=(2.20+1.00*np.sqrt(np.clip(1-u*u,0,1))+.30*side)
  crease=zh+arch
  r=np.linalg.norm(P-c,axis=1)
  protect=smooth(rad.max()+.55,rad.max()+1.35,r)
  anterior=(1-smooth(-4,1,y))
  above= z-zh;below=zl-z
  v=visible*span*protect*anterior
  # Recess is a real sculpted trough; narrow outward mound forms upper
  # fold edge. Zero displacement on actual contact/aperture rim.
  top=v*smooth(.65,1.55,above)*(-config['upper_crease']*G(z-crease,config['crease_width'])+config['upper_rim']*G(z-(crease+1.35),1.05))
  # Under-eye volume remains soft, no harsh painted aging line.
  low=v*smooth(.65,1.5,below)*(config['lower_rim']*G(below-1.8,1.0)-config['lower_fold']*G(below-3.6,1.05))
  # Small physical endpoint transition extrapolates outer aperture corner
  # but does not move the actual tear line or orbit geometry.
  idx=-1 if signe>0 else 0;outer=xx[idx];outerz=.5*(lo[idx]+hi[idx])
  distx=signe*(x-outer)
  outer_mask=smooth(.45,1.25,distx)*(1-smooth(2.9,5.0,distx))*visible*anterior*protect
  outercrease=-config['outer_crease']*outer_mask*G(z-(outerz+.30*distx),.8)
  put('eye_'+('L'if signe>0 else 'R'),top+low+outercrease)
 # Lip vermilion contours: actual measured mouth centreline, anatomical
 # upper Cupid bow and lower lip body, tapered to the actual commissures.
 ax=abs(x);u=ax/(max(abs(mx.min()),abs(mx.max()))+.2)
 span=1-smooth(.78,1.02,u);height_factor=np.sqrt(np.clip(1-u*u,0,1))
 # Raise the two upper peaks and dip in centre. No applied lipstick.
 Hu=(6.45+.95*G(ax-5.2,2.6)-.65*G(x,2.5))*height_factor
 Hl=(6.75+.65*G(x,6.5))*height_factor
 upper=(z-hi0);lower=lo0-z; protect=smooth(.55,1.35,np.maximum(upper,lower))
 lipmask=visible*(1-smooth(-20,-12,y))*span*protect
 # Soft body, shallow actual vermilion ridge (not engraved outline), and
 # subtle exterior transition. The seam and actual inter-lip aperture stay.
 upper_body=config['upper_body']*G(qz-.56*Hu,np.maximum(1.15,.24*Hu))*smooth(.55,1.45,upper)
 lower_body=config['lower_body']*G(qz+.56*Hl,np.maximum(1.2,.25*Hl))*smooth(.55,1.45,lower)
 ub=config['upper_border']*G(qz-Hu,config.get('border_width',.85))-config.get('border_outer_groove',.12)*config['upper_border']*G(qz-Hu-1.1,1.0)
 lb=config['lower_border']*G(qz+Hl,config.get('border_width',.9))-config.get('border_outer_groove',.15)*config['lower_border']*G(qz+Hl+1.2,1.0)
 put('lip_volume_and_border',lipmask*(upper_body+lower_body+ub+lb))
 # Actual central philtrum volume between nose base and top lip. Slight
 # columns and a shallow centre groove, no texture or broad snarl.
 phil=visible*G(z+58.5,4.0)*(1-smooth(8,13,ax))*(1-smooth(-22,-12,y))
 put('philtrum',phil*(config['philtrum_ridge']*G(ax-2.9,1.35)-config['philtrum_groove']*G(x,1.5)))
 # Broad, very shallow labiomental transition (existing fold preserved).
 chin=visible*(1-smooth(-22,-13,y))*G(x,12)*G(z+84.1,2.65)
 put('labiomental',config['chin_transition']*chin)
 # Sculpt in local outward surface normal; original vertex order/UV remain.
 Q=P+amp[:,None]*N
 # Explicit eye-contact guard. Every near-orbit vertex inside guard zone
 # stays at original radial distance; farther vertices never cross guard.
 for c,rad,ex,lo,hi in eye_curves:
  r0=np.linalg.norm(P-c,axis=1);r1=np.linalg.norm(Q-c,axis=1)
  sphere_r=rad.max();near=(r0<sphere_r+.72)&(P[:,1]<c[1]+2)
  Q[near]=P[near]
  minimum=np.maximum(sphere_r+.38,r0-.62)
  sel=(r0<sphere_r+6.0)&(r0>=sphere_r+.72)&(P[:,1]<c[1]+2)&(r1<minimum)&(np.linalg.norm(Q-P,axis=1)>1e-7)
  Q[sel]=c+(Q[sel]-c)*(minimum[sel]/np.maximum(r1[sel],1e-9))[:,None]
 return Q,regions
# Three real soft-tissue sculpt strengths. Strong variants are trials,
# not to be selected if they introduce collisions/overstretch or look worse.
configs=[
 {'name':'subtle','upper_crease':.29,'crease_width':.83,'upper_rim':.14,'lower_rim':.12,'lower_fold':.06,'outer_crease':.10,'upper_body':.32,'lower_body':.28,'upper_border':.24,'lower_border':.17,'philtrum_ridge':.19,'philtrum_groove':.11,'chin_transition':.12},
 {'name':'defined','upper_crease':.49,'crease_width':.76,'upper_rim':.22,'lower_rim':.18,'lower_fold':.085,'outer_crease':.17,'upper_body':.55,'lower_body':.42,'upper_border':.39,'lower_border':.29,'philtrum_ridge':.30,'philtrum_groove':.17,'chin_transition':.20},
 {'name':'strong','upper_crease':.68,'crease_width':.68,'upper_rim':.29,'lower_rim':.23,'lower_fold':.11,'outer_crease':.23,'upper_body':.70,'lower_body':.53,'upper_border':.55,'lower_border':.39,'philtrum_ridge':.39,'philtrum_groove':.23,'chin_transition':.25},
 {'name':'soft_anatomy','upper_crease':.40,'crease_width':.92,'upper_rim':.16,'lower_rim':.14,'lower_fold':.06,'outer_crease':.14,'upper_body':.50,'lower_body':.38,'upper_border':.12,'lower_border':.06,'border_width':1.55,'border_outer_groove':0.,'philtrum_ridge':.24,'philtrum_groove':.13,'chin_transition':.18}]
def geometry(Q):
 a=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);b=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]])
 aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);dot=(a*b).sum(1)/np.maximum(aa*bb,1e-12)
 e=np.linalg.norm(Q[E[:,1]]-Q[E[:,0]],axis=1)/np.maximum(np.linalg.norm(P[E[:,1]]-P[E[:,0]],axis=1),1e-12)
 shift=np.linalg.norm(Q-P,axis=1)
 return {'base_vertices':len(P),'base_triangles':len(T),'affected_over_.015mm':int((shift>.015).sum()),'max_displacement_mm':float(shift.max()),'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles_source':int((aa<1e-9).sum()),'degenerate_triangles_candidate':int((bb<1e-9).sum()),'edge_stretch_percentiles':{str(k):float(np.percentile(e,k))for k in [0,1,5,50,95,99,100]},'neck_unchanged':bool(np.array_equal(P[P[:,2]<-125],Q[P[:,2]<-125]))}
out={'source':'true Catmull-Clark level3 interpolated independent V278 A03 surface','variants':[]}
for c in configs:
 Q,regions=sculpt(c);m=geometry(Q);out['variants'].append({'config':c,'affected_regions':regions,'geometry':m});np.savez_compressed(D/(c['name']+'-dense-sculpt.npz'),vertices=(Q/1000).astype(np.float32));print(c['name'],m,regions,flush=True)
json.dump(out,open(D/'direct-sculpt-metrics.json','w'),indent=2)
