import bpy,numpy as np,hashlib,json,struct
from pathlib import Path
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
R=Path.cwd();study=json.load(open('brow-groom-study-v267.json'))
def sha(a,attr,w,dtype=np.float32):
 v=np.empty(len(a)*w,dtype=dtype);a.foreach_get(attr,v);return hashlib.sha256(v.tobytes()).hexdigest()
def body_snap():
 o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data
 return {'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'uv':sha(m.uv_layers['NativeUV'].data,'uv',2),'material_indices':sha(m.polygons,'material_index',1,np.int32),'materials':[q.name for q in m.materials],'attrs':{a.name:sha(a.data,'color',4)for a in m.color_attributes},'keys':{k.name:(sha(k.data,'co',3),k.value,k.relative_key.name)for k in m.shape_keys.key_blocks},'matrix':[list(x)for x in o.matrix_world]}
def fingerprint(o):
 h=hashlib.sha256();m=o.data
 h.update(struct.pack('<fii',m.bevel_depth,m.bevel_resolution,m.resolution_u))
 for a in m.materials:
  h.update(a.name.encode());p=next(q for q in a.node_tree.nodes if q.type=='BSDF_PRINCIPLED');h.update(struct.pack('<6f',*p.inputs['Base Color'].default_value,p.inputs['Roughness'].default_value,p.inputs['Specular IOR Level'].default_value))
 for s in m.splines:
  h.update(struct.pack('<II',len(s.points),s.material_index))
  for q in s.points:h.update(struct.pack('<5f',*q.co,q.radius))
 h.update(struct.pack('<16f',*(q for r in o.matrix_world for q in r)))
 return h.hexdigest()
def snap(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 return body_snap(),{s:fingerprint(bpy.data.objects[study['actual_brow_groups'][s]['old_object']])for s in ('L','R')}
a,old=snap(266);b,arch=snap(267);assert a==b and len(a['keys'])-1==47 and old==arch
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bv=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[p.vertices[:]for p in me.polygons],all_triangles=False);ev.to_mesh_clear()
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)'];char=bpy.data.collections['RED LOTUS • editable character']
results={}
for side in ('L','R'):
 r=study['actual_brow_groups'][side];oldob=bpy.data.objects[r['old_object']];newob=bpy.data.objects[r['new_object']]
 assert oldob in archive.all_objects.values() and oldob.hide_render and oldob.hide_viewport and newob in char.all_objects.values() and not newob.hide_render
 oldpaths=[np.array([list(oldob.matrix_world@Vector(p.co[:3]))for p in s.points])for s in oldob.data.splines];newpaths=[np.array([list(newob.matrix_world@Vector(p.co[:3]))for p in s.points])for s in newob.data.splines];assert len(oldpaths)==len(newpaths)==r['actual_native_splines_before']
 O=np.concatenate(oldpaths);N=np.concatenate(newpaths);ds=np.linalg.norm(O-N,axis=1)
 # True skin clearance plus static nearest actual upper lash/upper lid control point.
 sd=[]
 for p in N:
  v=Vector(p);loc,n,_,_=bv.find_nearest(v);sd.append((v-loc).dot(n))
 assert min(sd)>0
 lidpts=[]
 for name in (f'V249 {side} actual upper lid margin',f'V250 {side} actual aperture-rooted upper lashes'):
  o=bpy.data.objects[name]
  for s in o.data.splines:
   lidpts.extend(o.matrix_world@Vector(p.co[:3])for p in s.points)
 kd=kdtree.KDTree(len(lidpts))
 for i,p in enumerate(lidpts):kd.insert(p,i)
 kd.balance()
 mind0=min(kd.find(Vector(p))[2] for p in O);mind1=min(kd.find(Vector(p))[2] for p in N)
 results[side]={'old_native_curve_fingerprint_restored':old[side],'old_group_archived':True,'candidate_native_points':len(N),'actual_loaded_coordinates_changed_over_1um':int((ds>1e-6).sum()),'max_displacement_mm':float(ds.max()*1000),'loaded_skin_centerline_signed_min_mm':float(min(sd)*1000),'loaded_negative_centers':int((np.array(sd)<0).sum()),'nearest_actual_upper_lash_or_lid_center_before_mm':mind0*1000,'nearest_actual_upper_lash_or_lid_center_after_mm':mind1*1000}
 assert mind1>.001,(side,mind1)
out={'all_47_native_face_keys_and_body_geometry_equal':True,'all_old_UV_attributes_material_assignments_equal':True,'both_original_brow_curves_archived_exact_fingerprint':True,'actual_group_invariants':results,'scope':'neutral static centerlines measured; not full animated follicle or eyelid collision proof'}
json.dump(out,open('brow-native-invariant-v267.json','w'),indent=2);print(out)
