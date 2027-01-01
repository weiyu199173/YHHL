"""V270 B: fix actual anomalous rows of six open crest ribbons plus the
corresponding 900 original 76-point groom strands. No new reference pixels,
no new hair geometry, no material or topology/UV/shape changes."""
import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'))
DG=bpy.context.evaluated_depsgraph_get()
def world(o,P):M=np.array(o.matrix_world);return P@M[:3,:3].T+M[:3,3]
def local(o,P):M=np.array(o.matrix_world.inverted());return P@M[:3,:3].T+M[:3,3]
def surface(name):
 o=bpy.data.objects[name];ev=o.evaluated_get(DG);me=ev.to_mesh();bv=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[list(p.vertices)for p in me.polygons]);ev.to_mesh_clear();return bv
body=surface('Continuous organic body and flexible suit');cap=surface('V17 true fitted continuous hair base cap')
def signed(B,p):
 q,n,_,dist=B.find_nearest(Vector(p));return (float((Vector(p)-q).dot(n)),q,n)if q else (float('nan'),None,None)
def safe(P,Q):
 """Keep original exterior points outside without huge nearest-point snaps.
 Restrict the whole actual cross row to the smallest valid blend if necessary."""
 n=0;maximum=0
 for j,(old,row)in enumerate(zip(P,Q)):
  init=row.copy();scale=1.
  for k,(a,b)in enumerate(zip(old,row)):
   if np.linalg.norm(a-b)<1e-9:continue
   for surf in (body,cap):
    d0,_,_=signed(surf,a);d1,_,_=signed(surf,b)
    if d0>.0003 and d1<.00015:
     lo,hi=0.,1.
     for step in range(14):
      mid=(lo+hi)/2;d,_,_=signed(surf,a+mid*(b-a))
      if d>.00015:lo=mid
      else:hi=mid
     scale=min(scale,lo*.98);n+=1
  if scale<1.:row[:]=old+scale*(row-old)
  maximum=max(maximum,float(np.linalg.norm(row-init,axis=1).max()*1000))
 return n,maximum
def metrics(A):
 w=np.linalg.norm(np.diff(A,axis=1),axis=2).sum(1)*1000
 e=np.linalg.norm(np.diff(A,axis=0),axis=2)*1000
 return {'width_median_mm':float(np.median(w)),'width_max_mm':float(w.max()),'rows_gt12mm':int((w>12).sum()),'rows_gt15mm':int((w>15).sum()),'edge_long_max_mm':float(e.max()),'edges_long_gt8mm':int((e>8).sum()),'row_widths_mm':w.tolist()}
def gauss_smooth(C,radius=4,sigma=2.1):
 kernel=np.exp(-.5*(np.arange(-radius,radius+1)/sigma)**2);kernel/=kernel.sum()
 return np.array([np.convolve(np.pad(C[:,j],radius,mode='edge'),kernel,mode='valid') for j in range(C.shape[1])]).T
def median_smooth(C,radius=2):
 return np.array([np.median(C[max(0,i-radius):i+radius+1],axis=0)for i in range(len(C))])
def smoothstep(t):return t*t*(3-2*t)
def repair(P,ribbon_id):
 w=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1)*1000
 e=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1)*1000
 bad=set(np.flatnonzero(w>12).tolist());d=np.flatnonzero(e>8);bad|=set(d)|set(d+1)
 region={r for b in bad for r in range(b-2,b+3)if 1<=r<=74}
 spans=[]
 for j in sorted(region):
  if not spans or j>spans[-1][-1]+1:spans.append([j])
  else:spans[-1].append(j)
 # #0 row20 is a healthy 4.8mm width anchor; A's nearest-cap snap
 # artificially enlarged it to 37mm, so preserve this exact actual row.
 if ribbon_id==0:spans=[ [j for j in span if j!=20] for span in spans]
 Q=P.copy();C=np.median(P,axis=1);S=gauss_smooth(median_smooth(C))
 gain=np.zeros(76)
 for span in spans:
  lo,hi=span[0]-1,span[-1]+1
  # Robust smoothed centerline, corrected to meet the two unchanged healthy
  # anchor rows. Linear cross-section interpolation transfers actual adjacent
  # 9-point ribbon shapes, eliminating longitudinal projection jumps.
  for j in span:
   t=(j-lo)/(hi-lo);corr=(1-t)*(C[lo]-S[lo])+t*(C[hi]-S[hi])
   lin=(1-t)*C[lo]+t*C[hi]
   sc=.72*(S[j]+corr)+.28*lin
   off=(1-t)*(P[lo]-C[lo])+t*(P[hi]-C[hi])
   # Force original native cross-row x (already smooth) to remain exact.
   q=sc+off;q[:,0]=P[j,:,0]
   # the outermost expanded rows blend into original, severe rows fully corrected
   weight=min(1.,(j-lo)/2,(hi-j)/2)
   Q[j]=P[j]+weight*(q-P[j]);gain[j]=weight
 return Q,spans,gain
def tri_field(P,Q):
 tris=[]
 for j in range(75):
  for k in range(8):
   a=j*9+k;b=a+1;c=a+10;d=a+9;tris.extend([[a,b,c],[a,c,d]])
 P=P.reshape(-1,3);Q=Q.reshape(-1,3);B=BVHTree.FromPolygons([Vector(x)for x in P],tris,all_triangles=True)
 return B,np.array(tris),P,Q
def bary_shift(p,fields):
 h=[(i,field[0].find_nearest(Vector(p)))for i,field in enumerate(fields)]
 i,hit=min(h,key=lambda x:x[1][3]if x[1][0]is not None else 1e9)
 loc,n,idx,dist=hit
 if loc is None or dist>.004:return np.zeros(3)
 B,t,P,Q=fields[i];tri=t[idx];a,b,c=P[tri];d1=b-a;d2=c-a;r=np.array(loc)-a;den=np.dot(d1,d1)*np.dot(d2,d2)-np.dot(d1,d2)**2
 if den<1e-22:return np.zeros(3)
 beta=(np.dot(d2,d2)*np.dot(r,d1)-np.dot(d1,d2)*np.dot(r,d2))/den;gamma=(np.dot(d1,d1)*np.dot(r,d2)-np.dot(d1,d2)*np.dot(r,d1))/den
 wt=np.clip([1-beta-gamma,beta,gamma],0,1);wt/=wt.sum();return (wt@(Q[tri]-P[tri]))*min(1,max(0,(.004-dist)/.002))
report={};fields=[]
for i in range(6):
 name=f'V67 actual outer crest glossy flowing ridge {i}';o=bpy.data.objects[name];m=o.data
 assert len(m.vertices)==684 and len(m.polygons)==600 and len(m.uv_layers)==1
 A=np.empty(684*3,dtype=np.float32);m.vertices.foreach_get('co',A);P=world(o,A.reshape(76,9,3))
 Q,spans,gain=repair(P,i);safe_count,safe_max=safe(P,Q)
 fields.append(tri_field(P,Q));delta=np.linalg.norm(Q-P,axis=2)*1000
 m.vertices.foreach_set('co',local(o,Q.reshape(-1,3)).astype(np.float32).ravel());m.update()
 # 150 original splines align exactly with the actual 76 rows.
 f=bpy.data.objects[f'V67 individual front outer crest fiber family {i}'];assert len(f.data.splines)==150
 F=np.array([[f.matrix_world@Vector(p.co[:3])for p in s.points]for s in f.data.splines]).transpose(1,0,2);G=F.copy()
 assert F.shape==(76,150,3)
 # Determine the original strand longitudinal u coordinate, and preserve
 # smooth individual trajectories rather than following the anomalous jumps.
 U=np.empty((76,150));old_offsets=np.empty_like(F)
 for j,(row,fp)in enumerate(zip(P,F)):
  a=row[:-1];v=row[1:]-a;t=np.clip(np.sum((fp[:,None,:]-a)*v,2)/np.maximum(np.sum(v*v,1),1e-15),0,1)
  pr=a+t[:,:,None]*v;ds=np.linalg.norm(fp[:,None,:]-pr,axis=2);idx=ds.argmin(1);ta=t[np.arange(150),idx]
  U[j]=(idx+ta)/8;old_offsets[j]=fp-pr[np.arange(150),idx]
 # Each of 900 paths retains its unique original median transverse location;
 # smooth only the affected rows, gently meeting healthy row endpoints.
 med=np.median(U[gain==0],axis=0);sm=U.copy()
 for z in range(3):
  t=sm.copy();t[1:-1]=.25*sm[:-2]+.5*sm[1:-1]+.25*sm[2:];sm=t
 for j in range(76):
  if gain[j]==0:continue
  u=np.clip((1-.8*gain[j])*U[j]+.8*gain[j]*(.65*med+.35*sm[j]),0,1)*8
  idx=np.minimum(7,np.floor(u).astype(int));ta=u-idx
  new=Q[j,idx]+ta[:,None]*(Q[j,idx+1]-Q[j,idx])
  across=Q[j,idx+1]-Q[j,idx]
  tan=(Q[min(75,j+1),idx]+ta[:,None]*(Q[min(75,j+1),idx+1]-Q[min(75,j+1),idx]))-(Q[max(0,j-1),idx]+ta[:,None]*(Q[max(0,j-1),idx+1]-Q[max(0,j-1),idx]))
  normals=np.cross(tan,across);normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-15)
  sign=np.sum(normals*(new-np.array([0,-.012,.21])),axis=1);normals[sign<0]*=-1
  off=old_offsets[j];signed_off=np.sum(off*normals,axis=1)
  # Remain an independent tapered native strand above the corrected actual row,
  # with small natural surface clearance while retaining original slight offsets.
  signed_new=np.clip(signed_off,.000065,.00016)
  G[j]=new+(1-.75*gain[j])*off+normals*(signed_new-(1-.75*gain[j])*signed_off)[:,None]
 F0=F.transpose(1,0,2);G0=G.transpose(1,0,2);dd=np.linalg.norm(G0-F0,axis=2)
 for k,s in enumerate(f.data.splines):
  if not np.any(dd[k]>1e-9):continue
  A=np.empty(76*4,dtype=np.float32);s.points.foreach_get('co',A);A=A.reshape(76,4);A[:,:3]=local(f,G0[k]).astype(np.float32);s.points.foreach_set('co',A.ravel())
 f.data.update_tag()
 report[name]={'before':metrics(P),'after':metrics(Q),'corrected_row_spans':[[x[0],x[-1]]for x in spans],'actual_moved_mesh_vertices':int((delta>.001).sum()),'max_mesh_delta_mm':float(delta.max()),'mesh_root_tip_exact':bool(np.array_equal(P[[0,75]],Q[[0,75]])),'actual_fiber_paths':150,'actual_fiber_points_moved':int((dd>1e-6).sum()),'max_fiber_delta_mm':float(dd.max()*1000),'fiber_name':f.name,'static_safeguard_adjustments':safe_count,'static_safeguard_max_mm':safe_max}
for o in list(bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].all_objects):
 if not o.name.startswith('V258 independent surface microbundles V67'):continue
 C=0;mx=0
 for s in o.data.splines:
  n=len(s.points);A=np.empty(n*4,dtype=np.float32);s.points.foreach_get('co',A);A=A.reshape(n,4);P=world(o,A[:,:3]);Q=P.copy()
  for j,p in enumerate(P):Q[j]+=bary_shift(p,fields)
  d=np.linalg.norm(Q-P,axis=1);C+=int((d>1e-6).sum());mx=max(mx,float(d.max()*1000));A[:,:3]=local(o,Q).astype(np.float32);s.points.foreach_set('co',A.ravel())
 o.data.update_tag();report[o.name]={'actual_moved_points':C,'max_delta_mm':mx,'actual_native_splines':len(o.data.splines)}
out={'baseline':'V269','candidate':'V270 B','scope':'six original open native 76x9 crest ribbons, 900 corresponding existing fibers and existing microbundle; local correction of real bad rows, not a global width squeeze','objects':report}
(R/'v67-native-repair-study-v270.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:{x:v[x]for x in ('actual_moved_mesh_vertices','max_mesh_delta_mm','actual_fiber_points_moved','static_safeguard_adjustments') if x in v}|({'before_width':v['before']['width_max_mm'],'after_width':v['after']['width_max_mm'],'before_long':v['before']['edge_long_max_mm'],'after_long':v['after']['edge_long_max_mm']}if 'before'in v else {})for k,v in report.items()},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v270.blend'),compress=True)
