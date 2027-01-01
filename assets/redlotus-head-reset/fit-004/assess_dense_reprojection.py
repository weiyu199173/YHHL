"""Private-input same-camera checking of actual dense geometry, preserving
A01 to A03 topology correspondence and transferring to A05 level3 nearest
surface. Public output is aggregate metrics only (no private coordinates)."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from pathlib import Path
R=Path.cwd();D=R/'fit-004'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-003/V278-selected-new-anatomy.blend'))
def evaluated(scene):
 bpy.context.window.scene=scene;bpy.context.view_layer.update()
 h=next(o for o in scene.objects if o.type=='MESH'and len(o.data.vertices)==3706)
 ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 pts=[v.co.copy()for v in m.vertices];t=[tuple(z.vertices)for z in m.loop_triangles];ev.to_mesh_clear();return pts,t
S0,T0=evaluated(bpy.data.scenes['A01 | constrained multiview fitted head']);S1,T1=evaluated(bpy.data.scenes['A03 | V278 selected anatomical contour']);assert T0==T1
b=BVHTree.FromPolygons(S0,T0,all_triangles=True,epsilon=0)
data=np.load(D/'dense-source-geometry-local.npz');P=data['vertices']/1000;tri=data['triangles'];dense_tree=BVHTree.FromPolygons([Vector(v)for v in P],tri.tolist(),all_triangles=True,epsilon=0)
prev=json.load(open(R/'fit-002b/actual-landmarks-private.json'));d=json.load(open(R/'fit-002b/fit-private-diagnostics.json'));r=json.load(open(R/'private-reference-landmarks-rechecked-v2.json'))
lookup={(x['view'],x['name']):x for x in prev}
# actual source and selected V278 eyeball transforms: p->uniform scale about
# its original centre as verified from V278 reopened matrix basis.
centers=[np.array(z['source_world_center_mm'])/1000 for z in json.load(open(R/'fit-003/V278-reopen-proof.json'))['eye_world_reference_audit']]
records=[]
for a in d['landmarks']:
 view=a['view'];n=a['name'];pt=Vector(np.asarray(lookup[(view,n)]['fit_actual_mm'])/1000)
 if 'pupil_center'in n or n=='eye_visible_center':
  cen=min(centers,key=lambda c:abs(c[0]-pt.x));q=Vector(cen+(np.array(pt)-cen)*1.075);records.append((view,n,a['target'],q,q,None,0.));continue
 near,no,i,dist=b.find_nearest(pt)
 q=barycentric_transform(near,*[S0[j]for j in T0[i]],*[S1[j]for j in T1[i]])
 dd,nn,k,delta=dense_tree.find_nearest(q)
 records.append((view,n,a['target'],q,dd,k,delta))
cam=d['camera_fit']
def project(q,c,v):
 scale,tx,ty,yaw,pitch=c
 if v=='front':right=np.array([np.cos(yaw),-np.sin(yaw),0]);deep=np.array([np.sin(yaw),np.cos(yaw),0])
 else:right=np.array([np.sin(yaw),-np.cos(yaw),0]);deep=np.array([np.cos(yaw),np.sin(yaw),0])
 q=np.array(q)*1000
 return np.array([scale*(q@right)+tx,-scale*(q[2]*np.cos(pitch)+(q@deep)*np.sin(pitch))+ty])
weights={}
for v,panel in [('front','front_panel'),('side','side_panel')]:
 for z in r[panel]['points']:
  n=z['name'];w=z['confidence']**2
  if 'outer_canthus'in n:w*=.6
  if 'inner_canthus'in n:w*=.65
  if v=='side'and n in {'brow_front_contour','eye_visible_center','nasion_bridge'}:w*=.5
  weights[(v,n)]=np.sqrt(w)
for side in ['image_left','image_right']:
 for i,z in enumerate([x for x in r['front_panel']['silhouette_low_confidence']if x['side']==side]):weights[('front',f'{side}_jaw_{i}')]=np.sqrt(z['confidence']**2*.72)
H={}
for v in ('front','side'):
 rows=[x for x in d['landmarks']if x['view']==v];eye=[x['target'][1]for x in rows if x['name']in ['image_left_pupil_center','image_right_pupil_center','eye_visible_center']]
 H[v]=abs(next(x['target'][1]for x in rows if x['name']=='chin_bottom')-np.mean(eye))
def assess(Q,source_level2=False):
 out=[]
 for v,n,t,p,near,k,dist in records:
  if source_level2 or k is None:q=p
  else:
   ids=tri[k];q=barycentric_transform(near,*[Vector(P[j])for j in ids],*[Vector(Q[j])for j in ids])
  c=cam[:5]if v=='front'else cam[5:];proj=project(q,c,v);err=100*np.linalg.norm(proj-t)/H[v]
  out.append((v,n,float(err),proj.tolist()))
 return out
def stats(rows):
 q={}
 for v in ('front','side'):
  s=[x[2]for x in rows if x[0]==v and weights[(v,x[1])]>=.58]
  q[v]={'n':len(s),'median_percent':float(np.median(s)),'p90_percent':float(np.percentile(s,90))}
 for region,fn in [('front_jaw',lambda v,n:v=='front'and 'jaw'in n),('front_eyes',lambda v,n:v=='front'and ('canthus'in n or 'pupil'in n)),('front_mouth',lambda v,n:v=='front'and ('lip'in n or 'mouth'in n)),('side_nose_mouth',lambda v,n:v=='side'and ('nose'in n or 'nasal'in n or 'lip'in n or 'mouth'in n or n=='subnasale'))]:
  a=[e for v,n,e,_ in rows if fn(v,n)];q[region]={'n':len(a),'median_percent':float(np.median(a)),'p90_percent':float(np.percentile(a,90))}
 return q
base=assess(P,True);dense=assess(P)
out={'camera_policy':'Same V277 independent approximate cameras; no recalibration, A01 to A03 true subdiv2 barycentric, closest level3 triangle then exact barycentric transfer; not physical 3D metrology','dense_transfer_max_mm':max(x[-1]for x in records)*1000,'V278_level2':stats(base),'V279_dense_source':stats(dense),'variants':{}}
priv={'V278_level2':base,'V279_dense_source':dense}
for f in sorted(D.glob('*-dense-sculpt.npz')):
 n=f.name.replace('-dense-sculpt.npz','');Q=np.load(f)['vertices'];q=assess(Q);out['variants'][n]=stats(q);priv[n]=q
json.dump(out,open(D/'dense-fixed-camera-reprojection.json','w'),indent=2)
json.dump(priv,open(D/'private-dense-reprojection.json','w'),indent=2)
print(json.dumps(out,indent=2))
