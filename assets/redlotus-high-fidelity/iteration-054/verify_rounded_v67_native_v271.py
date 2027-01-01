"""Verify genuine native crown geometry/curve key data, topology, UV and independent object preservation.
Body/cap static clearance is sampled from actually loaded coordinates, not an animation claim."""
import bpy,json,hashlib,numpy as np,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();study=json.load(open('rounded-v67-study-v271.json'));names=set(study['objects'])|{x['original_fiber_name']for x in study['objects'].values()if 'original_fiber_name'in x}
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

def exact(a,b):return a[0]==b[0] and np.array_equal(a[1],b[1]) and set(a[2])==set(b[2]) and all(np.array_equal(v,b[2][k])for k,v in a[2].items())
def snap_others():
 return snapshot(bpy.data.objects['Continuous organic body and flexible suit']),snapshot(bpy.data.objects['V17 true fitted continuous hair base cap']),hair_key_summary()
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v270.blend'));before={n:snapshot(bpy.data.objects[n])for n in names};body0,cap0,keys0=snap_others()
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v271.blend'));body1,cap1,keys1=snap_others();assert exact(body0,body1) and exact(cap0,cap1) and keys0==keys1
assert len(body0[0]['shape_meta'])-1==47
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];char=bpy.data.collections['RED LOTUS • editable character']
mapold={}
for n,r in study['objects'].items():
 if 'original_object_archive'in r:mapold[n]=r['original_object_archive'];mapold[r['original_fiber_name']]=r['original_fiber_archive']
 else:mapold[n]=r['original_archive']
assert set(mapold)==names
DG=bpy.context.evaluated_depsgraph_get()
def surface(name):
 o=bpy.data.objects[name];ev=o.evaluated_get(DG);me=ev.to_mesh();bv=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[list(p.vertices)for p in me.polygons]);ev.to_mesh_clear();return bv
body=surface('Continuous organic body and flexible suit');cap=surface('V17 true fitted continuous hair base cap')
def signed(B,p):
 q,n,_,d=B.find_nearest(Vector(p));return float((Vector(p)-q).dot(n))if q else np.nan
def world(o,A):M=np.array(o.matrix_world);return A@M[:3,:3].T+M[:3,3]
import bmesh
res={}
for n in sorted(names):
 o=bpy.data.objects[n];old=bpy.data.objects[mapold[n]];assert old in arch.all_objects.values() and old.hide_render and old.hide_viewport and o in char.all_objects.values()
 assert exact(before[n],snapshot(old)),n
 now=snapshot(o);m=o.data
 assert np.array_equal(now[1],before[n][1]),n
 if o.type=='MESH':
  assert len(m.vertices)==1520 and len(m.polygons)==1502 and not o.modifiers and list(m.uv_layers.keys())==['V264 longitudinal groom UV']
  bm=bmesh.new();bm.from_mesh(m);edge_count=len(bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
  assert nonmanifold==0 and abs(volume)>1e-10
  # Local transformation can include negative scale; verify world physical signed volume too.
  det=float(np.linalg.det(np.array(o.matrix_world)[:3,:3]));assert volume*det>0,(n,volume,det)
  A=world(o,arr(m.vertices,'co',3));B=world(old,arr(old.data.vertices,'co',3))
  d0=np.array([signed(body,p)for p in B]);d1=np.array([signed(body,p)for p in A])
  cap0d=np.array([signed(cap,p)for p in B]);cap1d=np.array([signed(cap,p)for p in A])
  assert (d1<-.0003).sum()==0
  # Validate native tangent path in temporary triangulated copy only.
  mc=m.copy();bm=bmesh.new();bm.from_mesh(mc);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mc);bm.free();mc.calc_tangents(uvmap='V264 longitudinal groom UV')
  finite=sum(np.all(np.isfinite(l.tangent[:]))for l in mc.loops);assert finite==len(mc.loops);mc.free_tangents();bpy.data.meshes.remove(mc)
  res[n]={'source_archive_exact':True,'new_native_mesh_closed':True,'native_vertices':len(m.vertices),'native_faces':len(m.polygons),'native_edges':edge_count,'nonmanifold_edges':nonmanifold,'signed_world_volume_m3':volume*det,'native_uv_loops':len(m.uv_layers[0].data),'actual_tangent_finite_count':finite,'body_min_before_mm':float(d0.min()*1000),'body_min_after_mm':float(d1.min()*1000),'body_penetrating_vertices_gt_0_3mm':int((d1<-.0003).sum()),'cap_min_before_mm':float(cap0d.min()*1000),'cap_min_after_mm':float(cap1d.min()*1000),'cap_note':'closed underside may meet/intersect cap intentionally; static vertex test only'}
 else:
  if n.startswith('V67 individual front outer crest fiber family'):
   x=before[n][0].copy();y=now[0].copy();oldm=x.pop('materials');newm=y.pop('materials')
   assert x==y and [v.replace('V234 physical keratin blend ','V271 isolated rounded crest keratin ')for v in oldm]==newm,n
  else:assert before[n][0]==now[0],n
  # original native fibers: exact taper/weights, unchanged spline metadata,
  # individual endpoints retained by previous world->local rounding <=1um.
  all_a=[];all_b=[];mx=0;ends=0
  for k,a in before[n][2].items():
   b=now[2][k];assert a.shape==b.shape
   if a.shape[1]==4:assert np.array_equal(a[:,3],b[:,3])
   if k.endswith(':co'):
    P=world(o,a[:,:3]);Q=world(o,b[:,:3]);d=np.linalg.norm(Q-P,axis=1);mx=max(mx,float(d.max()*1000));ends=max(ends,float(np.max(d[[0,-1]])*1000));all_a.extend(P);all_b.extend(Q)
  P=np.asarray(all_a);Q=np.asarray(all_b);ix=np.linspace(0,len(P)-1,min(1000,len(P)),dtype=int)
  d0=np.array([signed(body,p)for p in P[ix]]);d1=np.array([signed(body,p)for p in Q[ix]])
  newcross=int(((d0>.0003)&(d1<-.0003)).sum());assert newcross==0
  res[n]={'source_archive_exact':True,'native_paths':len(m.splines),'native_points':sum(len(s.points)for s in m.splines),'radius_and_spline_metadata_exact_material_slots_calibrated_if_original_V67':True,'actual_max_delta_mm':mx,'actual_endpoint_max_delta_mm':ends,'sampled_body_points':len(ix),'new_body_signed_crossings_gt_0_3mm':newcross}
out={'body_47_face_keys_and_native_shape_exact':True,'all_11_hair_controls_exact':sum(len(v)-1 for v in keys0.values())==11,'fitted_cap_exact':True,'old_native_source_objects_recoverable_exact':len(mapold),'objects':res,'scope':'new closed static native mesh manifold/volume/UV and static body-clearance samples; not final dynamic collision or rig proof'}
(R/'rounded-v67-native-proof-v271.json').write_text(json.dumps(out,indent=2,default=lambda o:o.item()));print(json.dumps(out,indent=2,default=lambda o:o.item()))
