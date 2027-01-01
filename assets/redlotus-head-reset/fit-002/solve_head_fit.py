"""V277: constrained low-dimensional multiview fit of independent CC0 head source.
Private target supplied at runtime. No previous head geometry. All public metrics
are aggregate errors/geometry checks, not reference pixel coordinates.
Python scipy/numpy, then Blender applies actual candidate vertices and eye translations.
"""
import argparse,json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from scipy.special import expit
P=Path.cwd()
pa=argparse.ArgumentParser();pa.add_argument('--target',required=True);pa.add_argument('--output',default='fit-002');a=pa.parse_args()
D=P/a.output;D.mkdir(exist_ok=True)
src=json.load(open(P/'source-A-public-landmarks.json'))
g=np.load(P/'source-A-public-geometry.npz');v0=g['verts']*1000;s0=g['surface_verts']*1000
ref=json.load(open(a.target))
lm={k:{n:np.array(r['xyz'])*1000 for n,r in d.items()}for k,d in src['landmarks'].items()}
# Correct source-only landmarks: one canthus ray passed through aperture to the
# rear; exploit anatomical symmetry. Chin bottom is derived directly from the
# midsagittal profile, not a front ray through the neck.
p=lm['front']['image_right_inner_canthus'].copy();p[0]*=-1;lm['front']['image_left_inner_canthus']=p
p=lm['side']['chin_bottom'].copy();p[0]=0;lm['front']['chin_bottom']=p
# Auxiliary cheek/lower jaw points manually sourced from actual silhouette of
# public neutral rendering at the homologous vertical levels. Use low confidence
# target jaw outline (hair and armor partially obscure the original).
for idx,py in enumerate([390,433,492]):
 z=(271.448275862-py)*290/640
 for side,sign in [('image_left',-1),('image_right',1)]:
  near=s0[(abs(s0[:,2]-z)<1.3)&(s0[:,1]<24)]
  if len(near):
   n=f'{side}_jaw_{idx}'
   if n not in lm['front']:lm['front'][n]=near[np.argmax(sign*near[:,0])]
# Target is a draft human annotation, no claim of optical camera calibration.
# Refine on inspection: side visible eye is a pupil rather than outer eyelid.
for r in ref['side_panel']['points']:
 if r['name']=='eye_visible_center':
  if 'rechecked_xy' in r:r['xy']=r['rechecked_xy']
  r['confidence']=min(r['confidence'],.55)
records=[]
for view,key in [('front','front_panel'),('side','side_panel')]:
 for r in ref[key]['points']:
  n=r['name']
  if n not in lm[view]:continue
  # Outer canthi and side pupil are soft targets: conceptual art varies in pose
  # and the source has no rendered iris. Keep them from over-enlarging eyes.
  w=r['confidence']**2
  if 'outer_canthus' in n:w*=.6
  if 'inner_canthus' in n:w*=.65
  if view=='side' and n in {'brow_front_contour','eye_visible_center','nasion_bridge'}:w*=.5
  records.append((view,n,lm[view][n],np.array(r['xy'],float),w))
for side in ['image_left','image_right']:
 rs=[r for r in ref['front_panel']['silhouette_low_confidence'] if r['side']==side]
 for i,r in enumerate(rs):
  n=f'{side}_jaw_{i}'
  if n in lm['front']:records.append(('front',n,lm['front'][n],np.array(r['xy'],float),r['confidence']**2*.72))
view=np.array([0 if r[0]=='front'else 1 for r in records]);pts=np.array([r[2]for r in records]);tar=np.array([r[3]for r in records]);weights=np.sqrt([r[4]for r in records]);names=[r[1]for r in records]
# Six global RBF height bands. Smooth bounded displacement, neck boundary pinned.
cent=np.array([45.,2.,-32.,-64.,-94.,-114.])
width=np.array([33.,24.,20.,21.,22.,18.])
def fields(q):
 x,y,z=q.T
 k=np.exp(-.5*((z[:,None]-cent)/width)**2)
 k=k/(k.sum(axis=1,keepdims=True)+.18)
 # Pin entire lower neck and rear skull, gradual transition.
 neck=expit((z+133)/6)
 anterior=expit((12-y)/16)
 return x,y,z,k,neck,anterior
# Four bilateral local modes: aperture, nose width, mouth width and lip height.
# Movement is smooth and bounded; never change topology, never copy old morphs.
def warp(q,p):
 if len(p)==0:return q.copy()
 x,y,z,k,neck,ant=fields(q)
 scale=k@p[:6];depth=k@p[6:12];vert=k@p[12:18]
 # Width changes spread through bone/soft tissue, depth changes localized
 # anteriorly, height changes are broad but decay behind the face.
 out=q.copy()
 out[:,0]+=x*scale*neck
 out[:,1]+=depth*ant*neck
 out[:,2]+=vert*(.42+.58*ant)*neck
 if len(p)>18:
  sx=np.sign(x);absx=abs(x)
  # Saturating local expansion around actual eye center to preserve smoothness.
  w=np.exp(-.5*(((absx-33)/15)**2+((y+12)/15)**2+(z/13)**2))
  out[:,0]+=sx*(absx-33)/13*w*p[18]
  w=np.exp(-.5*((x/23)**2+((y+37)/16)**2+((z+37)/16)**2))
  out[:,0]+=x/15*w*p[19]
  w=np.exp(-.5*((x/30)**2+((y+27)/19)**2+((z+67)/16)**2))
  out[:,0]+=x/23*w*p[20]
  out[:,2]+=(z+68)/10*w*p[21]
 return out
def project(q,c,v):
 scale,tx,ty,yaw,pitch=c
 if v==0:
  right=np.array([np.cos(yaw),-np.sin(yaw),0]);deep=np.array([np.sin(yaw),np.cos(yaw),0])
 else:
  right=np.array([np.sin(yaw),-np.cos(yaw),0]);deep=np.array([np.cos(yaw),np.sin(yaw),0])
 h=q@right;up=q[:,2]*np.cos(pitch)+(q@deep)*np.sin(pitch)
 return np.c_[scale*h+tx,-scale*up+ty]
def predictions(c,p,points=pts,views=view):
 q=warp(points,p);out=np.zeros((len(q),2))
 for j in [0,1]:
  mask=views==j;out[mask]=project(q[mask],c[j*5:j*5+5],j)
 return out
# Camera pose measured separately for each drawing. Pixel scales based on
# source pupil separation and independent side vertical span.
f=tar[(view==0)&(np.array(names)=='image_left_pupil_center')][0];r=tar[(view==0)&(np.array(names)=='image_right_pupil_center')][0]
sf=np.linalg.norm(r-f)/65.74
ss=1.12
eye=(view==1)&(np.array(names)=='eye_visible_center');se=tar[eye][0]
cam0=np.array([sf,(f[0]+r[0])/2,(f[1]+r[1])/2,0.,0.,ss,se[0]-ss*14,se[1],np.deg2rad(15),0.])
# Adapt side scale to independent eye-to-chin extent; no hard merge with front.
side_chin=tar[(view==1)&(np.array(names)=='chin_bottom')][0]
ss=np.clip((side_chin[1]-se[1])/111.8,.80,1.5);cam0[5]=ss;cam0[6]=se[0]-ss*14
cl=np.array([sf*.88,cam0[1]-40,cam0[2]-35,-.12,-.14,ss*.83,cam0[6]-65,cam0[7]-35,-.08,-.27])
cu=np.array([sf*1.12,cam0[1]+40,cam0[2]+35,.12,.14,ss*1.20,cam0[6]+65,cam0[7]+35,.53,.23])
camstd=np.array([sf*.075,30,30,.09,.10,ss*.12,50,30,.20,.15])
pscale=np.r_[[.12]*6,[7.]*6,[12.]*6,[3.5,3.5,4.5,3.5]]
pl=np.r_[[-.12,-.12,-.16,-.19,-.20,-.18],[-9.]*6,[-15.]*6,[-4.5,-4.,-5.5,-4.]]
pu=-pl
def res(x,n):
 c=x[:10];p=x[10:]
 pred=predictions(c,p)
 # geometric error normalized to comparable mm across independently scaled panels
 scales=np.where(view==0,c[0],c[5])
 err=((pred-tar)/scales[:,None]*weights[:,None]*np.where(view==1,1.16,1.)[:,None]).ravel()
 rcam=(c-cam0)/camstd*1.6
 if not n:return np.r_[err,rcam]
 reg=p/pscale[:n]*2.9
 # Penalize abrupt variation between adjacent bands.
 smooth=np.r_[np.diff(p[:6])/.10,np.diff(p[6:12])/7,np.diff(p[12:18])/9]*1.8
 return np.r_[err,rcam,reg,smooth]
def optimize(n,init):
 return least_squares(lambda x:res(x,n),init,bounds=(np.r_[cl,pl[:n]],np.r_[cu,pu[:n]]),loss='soft_l1',f_scale=2.5,max_nfev=320,xtol=1e-9,ftol=1e-9).x
base=optimize(0,cam0);glob=optimize(18,np.r_[base,np.zeros(18)]);full=optimize(22,np.r_[glob,np.zeros(4)])
# Minimize subject to hard geometry limits: actual base edges/triangle normals.
def geometry(v):
 e=g['edges'];tri=g['triangles']
 length=lambda w:np.linalg.norm(w[e[:,1]]-w[e[:,0]],axis=1)
 rr=length(v)/np.maximum(length(v0),1e-10)
 n0=np.cross(v0[tri[:,1]]-v0[tri[:,0]],v0[tri[:,2]]-v0[tri[:,0]])
 n1=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
 a0=np.linalg.norm(n0,axis=1);a1=np.linalg.norm(n1,axis=1)
 dot=(n0*n1).sum(1)/np.maximum(a0*a1,1e-10)
 bn=g['boundary'];bottom=bn[v0[bn,2]<-135]
 return {'edge_stretch_percentiles':{str(k):float(np.percentile(rr,k))for k in [0,1,5,50,95,99,100]},'face_area_ratio_percentiles':{str(k):float(np.percentile(a1/np.maximum(a0,1e-10),k))for k in [0,1,50,99,100]},'normal_dot_min':float(dot.min()),'normal_dot_le_zero':int((dot<=0).sum()),'degenerate_candidate_triangles':int((a1<1e-8).sum()),'neck_bottom_displacement_max_mm':float(np.max(np.linalg.norm(v[bottom]-v0[bottom],axis=1)))if len(bottom)else None,'max_displacement_mm':float(np.max(np.linalg.norm(v-v0,axis=1)))}
def assess(x):
 c=x[:10];p=x[10:];pred=predictions(c,p);distance=np.linalg.norm(pred-tar,axis=1)
 # divide by actual reference eye to chin (observable face height, NOT skull height)
 heights=[]
 for j in range(2):
  eye_names=['image_left_pupil_center','image_right_pupil_center']if j==0 else ['eye_visible_center'];sel=(view==j)&np.isin(names,eye_names)
  chin=(view==j)&(np.array(names)=='chin_bottom');heights.append(abs(tar[chin][0,1]-tar[sel,1].mean()))
 scores={}
 for j,label in enumerate(['front','side']):
  sel=(view==j)&(weights>=.58)
  n=100*distance[sel]/heights[j]
  scores[label]={'n':int(len(n)),'median_percent_face_height':float(np.median(n)),'p90_percent_face_height':float(np.percentile(n,90)),'rms_mm':float(np.sqrt(np.mean((distance[sel]/c[j*5])**2)))}
 return scores
# Rate-limited local mode; select candidate only if geometry and fit both stable.
cands=[('baseline',base),('global',glob),('global_plus_local',full)]
reports=[]
for name,x in cands:
 vv=warp(v0,x[10:]);reports.append({'stage':name,'reprojection':assess(x),'geometry':geometry(vv)})
good=lambda m: m['normal_dot_le_zero']==0 and m['degenerate_candidate_triangles']==0 and m['edge_stretch_percentiles']['1']>.75 and m['edge_stretch_percentiles']['99']<1.28 and m['edge_stretch_percentiles']['0']>.55 and m['edge_stretch_percentiles']['100']<1.55
chosen=full if good(reports[-1]['geometry']) else glob
if not good(geometry(warp(v0,chosen[10:]))):
 # Backtracking within the global deformation, refit cameras, retain candidate.
 p=glob[10:].copy()
 for factor in [.8,.6,.4,.2]:
  pp=p*factor
  if good(geometry(warp(v0,pp))):
   cc=least_squares(lambda c:res(np.r_[c,pp],18),glob[:10],bounds=(cl,cu),loss='soft_l1',f_scale=2.5).x;chosen=np.r_[cc,pp];break
name='global_plus_local'if len(chosen)==32 else 'global'
q=warp(v0,chosen[10:])
# Preserve each actual eyeball geometry by rigid translation only; apply same
# local field to eyeball center, not its vertices (diameter unchanged).
eye=[]
for o in src['eye_geometry']:
 p=np.array(o['center'])*1000;shift=warp(p[None],chosen[10:])[0]-p;eye.append({'name':o['name'],'translation_m':(shift/1000).tolist()})
np.savez_compressed(D/'fitted-verts-private.npz',vertices=q/1000,source=v0/1000)
json.dump(eye,open(D/'eye-translations-private.json','w'),indent=2)
metrics={'source':'Blender Studio Human Base Meshes v1.4.1; A realistic female head subset','comparison':reports,'selected_candidate':name,'selected_reprojection':assess(chosen),'selected_geometry':geometry(q),'source_and_target_annotations_are_approximate':True,'cameras_independent':True,'camera_type':'orthographic surrogate with bounded pose and independent scale','error_denominator':'eye center to chin in each original image; highish confidence weighted subset; 2D annotation error not 3D accuracy','eyes':'rigid translation only; no anisotropic scale','old_face_used':False,'private_target_not_embedded':True}
json.dump(metrics,open(D/'fit-anonymous-metrics.json','w'),indent=2)
# Private numerical diagnostics, never published; enables subsequent exact fit.
pred=predictions(chosen[:10],chosen[10:]);json.dump({'camera_base':base[:10].tolist(),'camera_fit':chosen[:10].tolist(),'parameters':chosen[10:].tolist(),'landmarks':[{'view':r[0],'name':r[1],'source_mm':r[2].tolist(),'target':r[3].tolist(),'pred':p.tolist(),'error_px':float(np.linalg.norm(p-r[3]))}for r,p in zip(records,pred)]},open(D/'fit-private-diagnostics.json','w'),indent=2)
print(json.dumps(metrics,indent=2))
