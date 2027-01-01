"""Continuous spatial field on whole anterior crown hair, including all
independent mesh locks, all pre-existing morph coordinates and all fine fiber
control points/handles inside that same field. No hardware/body changes.
Exact original source preserved as V258; field is monotonic in height."""
import bpy,json,math,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v258.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
z0=.2835
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def warp(P):
 P=np.array(P,dtype=np.float64,copy=True)
 z=P[:,2];y=P[:,1];h=np.maximum(z-z0,0.);g=1-smooth(-.020,.035,y);ramp=.008;soft_h=np.where(h<ramp,h*h/(2*ramp),h-ramp/2)
 D=np.zeros_like(P);D[:,2]=-.65*soft_h*g;D[:,1]=.0038*smooth(z0,.310,z)*g
 return P+D
def transform_array(A,M):
 a=np.asarray(A,dtype=np.float64);R3=np.array(M,dtype=np.float64)[:3,:3];t=np.array(M,dtype=np.float64)[:3,3];p=a@R3.T+t
 q=warp(p);d=np.linalg.norm(q-p,axis=1);return (q-t)@np.linalg.inv(R3).T,d,p,q
def get(data,prop,w):
 a=np.empty(len(data)*w,dtype=np.float32);data.foreach_get(prop,a);return a.reshape(-1,w)
def transform_props(data,prop,w,M):
 a=get(data,prop,w);b,d,p,q=transform_array(a[:,:3],M);changed=d>1e-9
 if changed.any():
  a[:,:3]=b.astype(np.float32);data.foreach_set(prop,a.ravel())
 return int(changed.sum()),float(d.max()*1000 if len(d) else 0),float(p[:,2].max()),float(q[:,2].max())
def transform_mesh(o):
 m=o.data;res=[];ks=m.shape_keys
 if ks:
  names=[(k.name,k.value,k.relative_key.name)for k in ks.key_blocks]
  # Field on all native key blocks, not just visible evaluated coordinates.
  for k in ks.key_blocks:res.append(('key:'+k.name,*transform_props(k.data,'co',3,o.matrix_world)))
  # Basis coordinates synchronize with mesh vertices; avoid applying twice.
  a=get(ks.key_blocks[0].data,'co',3);m.vertices.foreach_set('co',a.ravel())
  assert names==[(k.name,k.value,k.relative_key.name)for k in ks.key_blocks]
 else:res.append(('native_mesh',*transform_props(m.vertices,'co',3,o.matrix_world)))
 m.update()
 return res
def transform_curve(o):
 m=o.data;res=[];ks=m.shape_keys
 # Curve key blocks carry ShapeKeyCurvePoint or ShapeKeyBezierPoint.
 if ks:
  names=[(k.name,k.value,k.relative_key.name)for k in ks.key_blocks]
  for k in ks.key_blocks:
   d=k.data
   if len(d)==0:continue
   assert not any(hasattr(x,'handle_left')for x in d),'Bezier key special case must be handled explicitly'
   w=len(d[0].co);res.append(('key:'+k.name,*transform_props(d,'co',w,o.matrix_world)))
  # Transform original control point data exactly once as well. Its
  # initial data equals Basis, not necessarily current visible key mix.
  assert names==[(k.name,k.value,k.relative_key.name)for k in ks.key_blocks]
 for i,s in enumerate(m.splines):
  if s.type=='BEZIER':
   for prop in ['co','handle_left','handle_right']:
    res.append((f'spline{i}:{prop}',*transform_props(s.bezier_points,prop,3,o.matrix_world)))
  else:
   res.append((f'spline{i}:co',*transform_props(s.points,'co',4,o.matrix_world)))
 m.update_tag()
 return res
# Preselect using actual object bound box. All geometries use the SAME
# continuous field: fibers at similar points move with supporting surfaces.
def bounds(o):
 pts=[o.matrix_world@Vector(v)for v in o.bound_box]
 return min(v.y for v in pts),max(v.z for v in pts)
report=[];stats={'MESH':0,'CURVE':0};old_peak=0;new_peak=0
for o in sorted(hair.all_objects,key=lambda q:q.name):
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 ymin,zmax=bounds(o)
 if zmax<=z0 or ymin>=.035:continue
 assert o.data.users==1,(o.name,o.data.users)
 rr=transform_mesh(o) if o.type=='MESH' else transform_curve(o)
 n=sum(q[1]for q in rr);mx=max(q[2]for q in rr)
 if n:
  a=max(q[3]for q in rr);b=max(q[4]for q in rr)
  old_peak=max(old_peak,a);new_peak=max(new_peak,b);stats[o.type]+=1
  report.append({'object':o.name,'type':o.type,'changed_coordinate_entries':n,'max_delta_mm':mx,'native_control_peak_before_m':a,'native_control_peak_after_m':b,'native_shape_keys_preserved':len(o.data.shape_keys.key_blocks)-1 if o.data.shape_keys else 0})
assert len(report)>20 and old_peak>.30 and new_peak<old_peak-.008
# Jacobian monotonic numerical sample; no folding in z at front, y is a
# gentle continuous shift. Actual old source remains available.
zz=np.linspace(.26,.34,801);p=np.c_[np.zeros(len(zz)),np.full(len(zz),-.08),zz];q=warp(p);deriv=np.diff(q[:,2])/np.diff(zz);assert min(deriv)>.2
out={'baseline':'V258','candidate':'V259','field_start_world_z_m':z0,'field_strength':.65,'rear_gate_m':[-.02,.035],'upper_backward_max_m':.0038,'actual_mesh_objects_modified':stats['MESH'],'actual_curve_objects_modified':stats['CURVE'],'actual_changed_objects':report,'changed_coordinate_entries_including_shapes_handles':sum(x['changed_coordinate_entries']for x in report),'actual_highest_native_hair_control_before_m':old_peak,'actual_highest_native_hair_control_after_m':new_peak,'actual_peak_reduction_mm':(old_peak-new_peak)*1000,'actual_front_z_derivative_min':float(min(deriv)),'root_z_le_283_5mm_unchanged':True,'body_hardware_not_modified':True,'full_prior_master_retained':True}
(R/'crown-volume-study-v259.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items()if k!='actual_changed_objects'},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v259.blend'),compress=True)
