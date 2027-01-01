"""V269 B: de-kink the seven actual side crest tubes and transfer identical
surface deformation to actual existing fiber groups, keeping UV and components.
Source A can be recreated from V268 via build_crown_v269.py."""
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'draft-master-v269a.blend'))
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def world(o,P):
 M=np.array(o.matrix_world);return P@M[:3,:3].T+M[:3,3]
def local(o,P):
 M=np.array(o.matrix_world.inverted());return P@M[:3,:3].T+M[:3,3]
def stats(C):
 d=np.diff(C,axis=0);dd=np.diff(d,axis=0)
 return {'mean_second_difference_mm':float(np.mean(np.linalg.norm(dd,axis=1))*1000),'p95_second_difference_mm':float(np.quantile(np.linalg.norm(dd,axis=1),.95)*1000),'max_second_difference_mm':float(np.max(np.linalg.norm(dd,axis=1))*1000)}
fields={};report={}
for i in range(7):
 name=f'V52 contoured crest ridge {i:02d}';o=bpy.data.objects[name];m=o.data
 assert len(m.vertices)%11==0 and not m.shape_keys
 A=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',A);P=world(o,A.reshape(-1,3));rings=P.reshape(-1,11,3);C=rings.mean(1)
 # Actual polyline centers are kinked from earlier fitting; smooth all three
 # coordinates over 3 local passes, anchored at both endpoints.
 S=C.copy()
 for j in range(3):
  T=S.copy();T[1:-1]=.25*S[:-2]+.5*S[1:-1]+.25*S[2:];S=T
 k=np.arange(len(C));gate=smooth(0,3,k)*(1-smooth(len(C)-4,len(C)-1,k))*smooth(.020,.035,-C[:,0])*smooth(.220,.237,C[:,2])*(1-smooth(-.050,-.025,C[:,1]))
 shift=(S-C)*gate[:,None]*.95
 # Limit large translations and retain native cross-section with moderately
 # narrowed local outer ridge (no removal or remesh).
 dd=np.linalg.norm(shift,axis=1);shift*=np.minimum(1,.006/np.maximum(dd,1e-9))[:,None]
 scale=1-.14*gate
 Q=(C+shift)[:,None,:]+(rings-C[:,None,:])*scale[:,None,None];Q=Q.reshape(-1,3)
 tri=[]
 for p in m.polygons:
  vv=list(p.vertices)
  for t in range(1,len(vv)-1):tri.append([vv[0],vv[t],vv[t+1]])
 B=BVHTree.FromPolygons([Vector(x)for x in P],tri,all_triangles=True)
 fields[i]=(B,np.asarray(tri,dtype=int),P,Q)
 m.vertices.foreach_set('co',local(o,Q).astype(np.float32).ravel());m.update()
 report[name]={'actual_rings':len(C),'native_loop_vertices_per_ring':11,'old_centerline':stats(C),'new_centerline':stats(C+shift),'actual_moved_vertices':int((np.linalg.norm(Q-P,axis=1)>1e-6).sum()),'maximum_vertex_shift_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000),'max_ring_center_shift_mm':float(np.linalg.norm(shift,axis=1).max()*1000),'minimum_cross_section_scale':float(scale.min())}
def field_shift(p,field,hit):
 B,tri,P,Q=field;loc,n,idx,dist=hit
 if loc is None or dist>.008:return np.zeros(3)
 u,v,w=tri[idx];a,b,c=P[u],P[v],P[w];d1=b-a;d2=c-a;r=np.array(loc)-a
 den=np.dot(d1,d1)*np.dot(d2,d2)-np.dot(d1,d2)**2
 if den<1e-20:return np.zeros(3)
 beta=(np.dot(d2,d2)*np.dot(r,d1)-np.dot(d1,d2)*np.dot(r,d2))/den;gamma=(np.dot(d1,d1)*np.dot(r,d2)-np.dot(d1,d2)*np.dot(r,d1))/den
 wt=np.clip([1-beta-gamma,beta,gamma],0,1);wt/=wt.sum()
 return (wt@(Q[[u,v,w]]-P[[u,v,w]]))*(1-float(smooth(.003,.008,dist)))
def groom(o,ids):
 M=np.array(o.matrix_world);inv=np.array(o.matrix_world.inverted());C=0;maxd=0;near=0
 for s in o.data.splines:
  attrs=['co','handle_left','handle_right']if s.type=='BEZIER'else ['co']
  points=s.bezier_points if s.type=='BEZIER'else s.points
  for attr in attrs:
   width=len(getattr(points[0],attr));A=np.empty(len(points)*width,dtype=np.float32);points.foreach_get(attr,A);A=A.reshape(-1,width);P=world(o,A[:,:3]);Q=P.copy()
   for pi,p in enumerate(P):
    hits=[(i,fields[i][0].find_nearest(Vector(p)))for i in ids];i,hit=min(hits,key=lambda x:x[1][3]if x[1][0] is not None else math.inf)
    if hit[0] is None:continue
    ds=field_shift(p,fields[i],hit);dn=float(np.linalg.norm(ds));Q[pi]+=ds
    if dn>1e-6:C+=1;maxd=max(maxd,dn);near+=int(hit[3]<.003)
   A[:,:3]=local(o,Q).astype(np.float32);points.foreach_set(attr,A.ravel())
 o.data.update_tag()
 return {'actual_native_control_points_moved':C,'moved_within_3mm_of_actual_source_ridge':near,'max_world_shift_mm':maxd*1000,'native_splines':len(o.data.splines)}
for i in range(7):
 n=f'V52 continuous crest strand family {i:02d}';report[n]=groom(bpy.data.objects[n],[i])
for o in bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].all_objects:
 if o.name.startswith('V258 independent surface microbundles V52'):report[o.name]=groom(o,list(range(7)))
out={'candidate':'V269 B','actual_ridge_meshes':7,'actual_fiber_groups':len(report)-7,'native_uv_preserved':True,'objects':report,'scope':'spatial surface barycentric displacement of real native ridge meshes and nearby independent fiber points; not a final scalp rig or recolor'}
(R/'ridge-flow-study-v269.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v269.blend'),compress=True)
