"""Anonymous metrics from actual final vertices and Blender-transferred
subdivision surface landmarks. Run after render_fitted_head.py. Private input
annotation and camera solver files remain local."""
import argparse,json,numpy as np
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--target',required=True);p.add_argument('--fit-dir',default='fit-002b');a=p.parse_args();R=Path.cwd();D=R/a.fit_dir
g=np.load(R/'source-A-public-geometry.npz');n=np.load(D/'final-verts-private.npz');P=n['source']*1000;Q=n['vertices']*1000
E=g['edges'];T=g['triangles']
def length(v):return np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1)
rr=length(Q)/np.maximum(length(P),1e-12)
def normal(v):return np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])
na=normal(P);nb=normal(Q);a0=np.linalg.norm(na,axis=1);a1=np.linalg.norm(nb,axis=1);dots=np.sum(na*nb,axis=1)/np.maximum(a0*a1,1e-12)
src=json.load(open('source-A-public-landmarks.json'));ey=json.load(open(D/'eye-translations-private.json'))
rad=[]
for o in src['eye_geometry']:
 c=np.array(o['center'])*1000;d=np.array(next(e['translation_m']for e in ey if e['name']==o['name']))*1000;v=P-c;dist=np.linalg.norm(v,axis=1);mask=(dist>10)&(dist<13.2)&(v[:,1]<.5);rad.extend((np.linalg.norm(Q[mask]-c-d,axis=1)-dist[mask]).tolist())
def pct(x):return {str(k):float(np.percentile(x,k))for k in [0,1,5,50,95,99,100]}
metrics={'actual_final_geometry':{'edge_stretch_ratio_percentiles':pct(rr),'face_area_ratio_percentiles':pct(a1/np.maximum(a0,1e-12)),'triangles_normal_change_cos_min':float(dots.min()),'negative_or_zero_normal_dot':int((dots<=0).sum()),'degenerate_final_triangles':int((a1<1e-8).sum()),'source_degenerate_triangles':int((a0<1e-8).sum()),'max_vertex_displacement_mm':float(np.linalg.norm(Q-P,axis=1).max()),'uv_connectivity_exact_verified_in_blender':True},'anatomical_eye_contact_proxy':{'source_contact_vertices':len(rad),'absolute_radial_change_p90_mm':float(np.percentile(np.abs(rad),90)),'max_outward_radial_change_mm':float(max(rad)),'max_inward_radial_change_mm':float(min(rad)),'proxy_only_not_complete_eye_motion_validation':True}}
r=json.load(open(a.target));d=json.load(open(D/'fit-private-diagnostics.json'));actual=json.load(open(D/'actual-landmarks-private.json'))
lookup={(x['view'],x['name']):x for x in actual}
weights={}
for view,panel in [('front','front_panel'),('side','side_panel')]:
 for z in r[panel]['points']:
  n=z['name'];w=z['confidence']**2
  if 'outer_canthus'in n:w*=.6
  if 'inner_canthus'in n:w*=.65
  if view=='side'and n in {'brow_front_contour','eye_visible_center','nasion_bridge'}:w*=.5
  weights[(view,n)]=np.sqrt(w)
for side in ['image_left','image_right']:
 for i,z in enumerate([x for x in r['front_panel']['silhouette_low_confidence']if x['side']==side]):weights[('front',f'{side}_jaw_{i}')]=np.sqrt(z['confidence']**2*.72)
def project(q,c,v):
 scale,tx,ty,yaw,pitch=c
 if v=='front':right=np.array([np.cos(yaw),-np.sin(yaw),0]);deep=np.array([np.sin(yaw),np.cos(yaw),0])
 else:right=np.array([np.sin(yaw),-np.cos(yaw),0]);deep=np.array([np.cos(yaw),np.sin(yaw),0])
 return np.array([scale*(q@right)+tx,-scale*(q[2]*np.cos(pitch)+(q@deep)*np.sin(pitch))+ty])
metrics['actual_surface_reprojection']={}
private=[]
for i,view in enumerate(['front','side']):
 rows=[x for x in d['landmarks']if x['view']==view]
 eye=[x['target'][1]for x in rows if x['name']in ['image_left_pupil_center','image_right_pupil_center','eye_visible_center']]
 chin=next(x['target'][1]for x in rows if x['name']=='chin_bottom');height=abs(chin-np.mean(eye))
 b=[];f=[];jaw_b=[];jaw_f=[]
 for x in rows:
  n=x['name'];t=np.array(x['target']);l=lookup[(view,n)];base=project(np.array(l['source_mm']),d['camera_base'][i*5:i*5+5],view);fit=project(np.array(l['fit_actual_mm']),d['camera_fit'][i*5:i*5+5],view)
  e0=100*np.linalg.norm(base-t)/height;e1=100*np.linalg.norm(fit-t)/height
  if weights[(view,n)]>=.58:b.append(e0);f.append(e1)
  if 'jaw'in n:jaw_b.append(e0);jaw_f.append(e1)
  private.append({'view':view,'name':n,'target':t.tolist(),'source_projection':base.tolist(),'actual_fit_projection':fit.tolist(),'baseline_percent':e0,'fit_percent':e1})
 stats=lambda v:{'n':len(v),'median':float(np.median(v)),'p90':float(np.percentile(v,90))}
 metrics['actual_surface_reprojection'][view]={'baseline':stats(b),'final':stats(f),'all_jaw_baseline':stats(jaw_b)if jaw_b else None,'all_jaw_final':stats(jaw_f)if jaw_f else None}
metrics['reprojection_units']='percent of independently annotated eye-to-chin distance; approximate author reference, not physical 3D metrology'
metrics['landmark_actual_source_surface_nearest_distance_max_mm']=max(x['source_surface_projection_mm']for x in actual)
json.dump(metrics,open(D/'actual-final-fit-metrics.json','w'),indent=2)
json.dump(private,open(D/'actual-private-reprojection.json','w'),indent=2)
print(json.dumps(metrics,indent=2))
