"""Verify genuine native crown geometry/curve key data, topology, UV and independent object preservation.
Body/cap static clearance is sampled from actually loaded coordinates, not an animation claim."""
import bpy,json,hashlib,numpy as np,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();study=json.load(open('v67-native-repair-study-v270.json'));names=set(study['objects'])|{x['fiber_name']for x in study['objects'].values()if 'fiber_name'in x}
def arr(data,prop,w,dtype=np.float32):
 a=np.empty(len(data)*w,dtype=dtype);data.foreach_get(prop,a);return a.reshape(-1,w)
def dig(a):return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()
def mesh_inv(m):
 return {'edges':dig(arr(m.edges,'vertices',2,np.int32)),'loops':dig(arr(m.loops,'vertex_index',1,np.int32)),'poly_mat':dig(arr(m.polygons,'material_index',1,np.int32)),'UVs':{u.name:dig(arr(u.data,'uv',2)) for u in m.uv_layers},'materials':[q.name if q else ''for q in m.materials],'attrs':{a.name:dig(arr(a.data,'color',4))for a in m.color_attributes},'shape_meta':[(k.name,k.value,k.relative_key.name)for k in m.shape_keys.key_blocks]if m.shape_keys else []}
def snapshot(o):
 m=o.data;matrix=np.array(o.matrix_world);data={};mats=[a.name if a else ''for a in m.materials]
 if o.type=='MESH':
  iv=mesh_inv(m);data['verts']=arr(m.vertices,'co',3)
  if m.shape_keys:
   for k in m.shape_keys.key_blocks:data['key:'+k.name]=arr(k.data,'co',3)
 elif o.type=='CURVE':
  iv={'materials':mats,'bevel':(m.bevel_depth,m.bevel_resolution,m.resolution_u),'spline_meta':[(s.type,s.material_index,s.use_cyclic_u,len(s.bezier_points)if s.type=='BEZIER'else len(s.points))for s in m.splines],
      'radii':[dig(arr(s.bezier_points if s.type=='BEZIER' else s.points,'radius',1))for s in m.splines],
      'shape_meta':[(k.name,k.value,k.relative_key.name)for k in m.shape_keys.key_blocks]if m.shape_keys else []}
  for k,s in enumerate(m.splines):
   if s.type=='BEZIER':
    for prop in ('co','handle_left','handle_right'):data[f'{k}:{prop}']=arr(s.bezier_points,prop,3)
   else:data[f'{k}:co']=arr(s.points,'co',4)
  if m.shape_keys:
   for k in m.shape_keys.key_blocks:data['key:'+k.name]=arr(k.data,'co',len(k.data[0].co))
 else:raise ValueError(o.type)
 return iv, matrix,data
def hair_key_summary():
 return {o.name:[(k.name,k.value,k.relative_key.name)for k in o.data.shape_keys.key_blocks] for o in bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].all_objects if o.data.shape_keys}
def snapshot_file(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 char=bpy.data.collections['RED LOTUS • editable character'];snap={n:snapshot(bpy.data.objects[n])for n in names};body=snapshot(bpy.data.objects['Continuous organic body and flexible suit']);cap=snapshot(bpy.data.objects['V17 true fitted continuous hair base cap'])
 return snap,body,cap,hair_key_summary()
def exact(x,y):return x[0]==y[0] and np.array_equal(x[1],y[1]) and set(x[2])==set(y[2]) and all(np.array_equal(a,y[2][k])for k,a in x[2].items())
a,body0,cap0,keys0=snapshot_file(269);b,body1,cap1,keys1=snapshot_file(270)
assert exact(body0,body1) and exact(cap0,cap1) and keys0==keys1
assert len(body0[0]['shape_meta'])-1==47
dg=bpy.context.evaluated_depsgraph_get()
def bv(n):
 o=bpy.data.objects[n];ev=o.evaluated_get(dg);me=ev.to_mesh();b=BVHTree.FromPolygons([o.matrix_world@p.co for p in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear();return b
body_bvh=bv('Continuous organic body and flexible suit');cap_bvh=bv('V17 true fitted continuous hair base cap')
def clearance(B,p):
 q,n,_,dist=B.find_nearest(Vector(p));return float((Vector(p)-q).dot(n)) if q else float('nan')
res={};pts0=[];pts1=[]
for name in sorted(names):
 old,new=a[name],b[name]
 if name.startswith('V67 actual outer crest'):
  a_meta=old[0].copy();b_meta=new[0].copy()
  assert a_meta.pop('materials')==['V264 groom aligned | V67 natural swept warm auburn ridge volume'] and b_meta.pop('materials')==['V270 restrained auburn directional ribbon support']
  assert a_meta==b_meta
 else:assert old[0]==new[0]
 assert np.array_equal(old[1],new[1]) and set(old[2])==set(new[2])
 mat=old[1];C=0;mx=0
 for k,P in old[2].items():
  Q=new[2][k];assert P.shape==Q.shape
  if P.shape[1]==4:assert np.array_equal(P[:,3],Q[:,3])
  d=np.linalg.norm((Q[:,:3]-P[:,:3])@mat[:3,:3].T,axis=1);C+=int((d>1e-6).sum());mx=max(mx,float(d.max()*1000))
  # For base mesh or spline actual controls, not duplicate shape coordinates/handles.
  if k=='verts' or (k.endswith(':co') and not k.startswith('key:')):
   inds=np.flatnonzero(d>1e-6);stride=max(1,len(inds)//100);inds=inds[::stride]
   pts0.extend(P[inds,:3]@mat[:3,:3].T+mat[:3,3]);pts1.extend(Q[inds,:3]@mat[:3,:3].T+mat[:3,3])
 res[name]={'changed_native_entries_over_1um':C,'max_world_displacement_mm':mx,'native_metadata_topology_UV_exact':True,'native_shape_keys':old[0]['shape_meta']}
# Sample paired points in deterministic evenly-spaced traversal, bound total to 8k.
p0=np.asarray(pts0);p1=np.asarray(pts1);ix=np.linspace(0,len(p0)-1,min(8000,len(p0)),dtype=int)
s={}
for key,B in [('body',body_bvh),('cap',cap_bvh)]:
 D0=np.array([clearance(B,p0[i])for i in ix]);D1=np.array([clearance(B,p1[i])for i in ix]);newcross=(D0>.0003)&(D1<-.0003)
 s[key]={'sampled_moved_native_points':len(ix),'median_signed_before_mm':float(np.nanmedian(D0)*1000),'median_signed_after_mm':float(np.nanmedian(D1)*1000),'new_signed_surface_crossings_gt_0_3mm':int(newcross.sum()),'new_crossing_min_after_mm':float(np.nanmin(D1[newcross])*1000)if newcross.any()else None,'old_negative_centers':int((D0<0).sum()),'new_negative_centers':int((D1<0).sum())}
out={'actual_native_objects_changed_over_1um':sum(v['changed_native_entries_over_1um']>0 for v in res.values()),'planned_native_objects':len(names),'native_shape_keys_preserved_total_hair':sum(len(x)-1 for x in keys0.values()),'body_47_face_keys_exact':True,'actual_fitted_scalp_cap_exact':True,'metadata_UV_and_topology_exact_except_six_intentional_material_slots':True,'all_hair_shape_controls_retained':keys0,'sampled_signed_clearances':s,'objects':res,'scope':'static sampled signed nearest surface distances for native moved control points; not full evaluated surface or animation collision proof'}
(R/'v67-native-invariant-v270.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items()if k not in ('objects','all_hair_shape_controls_retained')},indent=2))
assert s['body']['new_signed_surface_crossings_gt_0_3mm']==0
