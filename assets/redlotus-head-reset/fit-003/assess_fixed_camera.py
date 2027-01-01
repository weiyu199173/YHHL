"""Reproject actual surface correspondences from previous independently
calibrated camera, without refitting camera to make sculpt appear better.
Runs on private calibration; output anonymous metrics only for publication."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from pathlib import Path
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'fitted female head'in o.name)
v0=np.array([q.co[:]for q in h.data.vertices])
def evaluate(v):
 for q,p in zip(h.data.vertices,v):q.co=p
 h.data.update();bpy.context.view_layer.update();e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles()
 pts=[q.co.copy()for q in m.vertices];tris=[tuple(t.vertices)for t in m.loop_triangles];e.to_mesh_clear();return pts,tris
P0,T=evaluate(v0);b=BVHTree.FromPolygons(P0,T,all_triangles=True)
l=json.load(open(R/'fit-002b/actual-landmarks-private.json'));d=json.load(open(R/'fit-002b/fit-private-diagnostics.json'));r=json.load(open(R/'private-reference-landmarks-rechecked-v2.json'))
lookup={(x['view'],x['name']):x for x in l};records=[]
for x in d['landmarks']:
 n=x['name'];view=x['view'];actual=lookup[(view,n)];p=Vector(np.asarray(actual['fit_actual_mm'])/1000)
 eye='pupil_center'in n or n=='eye_visible_center'
 if eye:near=p;i=None;dist=0.
 else:near,no,i,dist=b.find_nearest(p)
 records.append((view,n,x['target'],p,near,i,dist))
def project(q,c,v):
 scale,tx,ty,yaw,pitch=c
 if v=='front':right=np.array([np.cos(yaw),-np.sin(yaw),0]);deep=np.array([np.sin(yaw),np.cos(yaw),0])
 else:right=np.array([np.sin(yaw),-np.cos(yaw),0]);deep=np.array([np.cos(yaw),np.sin(yaw),0])
 q=np.array(q)*1000
 return np.array([scale*(q@right)+tx,-scale*(q[2]*np.cos(pitch)+(q@deep)*np.sin(pitch))+ty])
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
cam=d['camera_fit']
faceheight={}
for view in ('front','side'):
 rows=[x for x in d['landmarks']if x['view']==view];eyes=[x['target'][1]for x in rows if x['name']in ['image_left_pupil_center','image_right_pupil_center','eye_visible_center']]
 faceheight[view]=abs(next(x['target'][1]for x in rows if x['name']=='chin_bottom')-np.mean(eyes))
eye_centers=[np.array(z['center_mm'])/1000 for z in json.load(open(D/'anatomy-probe.json'))['eyes']]
def assess(v,eye_scale=1.):
 pts,t=evaluate(v);assert T==t;out=[]
 for view,n,target,p,near,i,dist in records:
  if i is None:
   c0=min(eye_centers,key=lambda c:abs(c[0]-p.x));q=Vector(c0+(np.array(p)-c0)*eye_scale)
  else:q=barycentric_transform(near,*[P0[j]for j in T[i]],*[pts[j]for j in T[i]])
  c=cam[:5]if view=='front'else cam[5:];proj=project(q,c,view);e=100*np.linalg.norm(proj-target)/faceheight[view]
  out.append((view,n,e,proj.tolist()))
 return out
base=assess(v0)
def summary(rows):
 out={}
 for view in ('front','side'):
  sel=[x[2]for x in rows if x[0]==view and weights[(view,x[1])]>=.58]
  out[view]={'n':len(sel),'median_percent':float(np.median(sel)),'p90_percent':float(np.percentile(sel,90))}
 for region,match in [('front_jaw',lambda v,n:v=='front'and 'jaw'in n),('front_eye',lambda v,n:v=='front'and ('canthus'in n or 'pupil'in n)),('front_mouth',lambda v,n:v=='front'and ('lip'in n or 'mouth'in n)),('side_nose_mouth',lambda v,n:v=='side'and ('nose'in n or 'nasal'in n or 'lip'in n or 'mouth'in n or n=='subnasale'))]:
  sel=[e for v,n,e,_ in rows if match(v,n)];out[region]={'n':len(sel),'median_percent':float(np.median(sel)),'p90_percent':float(np.percentile(sel,90))}
 return out
o={'baseline':summary(base),'variants':{},'camera_policy':'Fixed V277 surrogate cameras, unchanged; same private draft labels, no camera recalibration. Percent of independent eye-to-chin distance. Not a physical 3D target.'}
priv={'baseline':base}
for f in sorted(D.glob('*-geometry.npz')):
 aa=np.load(f);v=aa['vertices'];rows=assess(v,float(aa['eye_scale'])if 'eye_scale'in aa else 1.);name=f.name.replace('-geometry.npz','');o['variants'][name]=summary(rows);priv[name]=rows
json.dump(o,open(D/'fixed-camera-reprojection.json','w'),indent=2)
json.dump(priv,open(D/'private-candidate-reprojection.json','w'),indent=2)
print(json.dumps(o,indent=2))
