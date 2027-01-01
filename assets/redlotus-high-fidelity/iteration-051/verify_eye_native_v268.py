import bpy,numpy as np,hashlib,json,struct
from pathlib import Path
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
R=Path.cwd()
def sha(a,attr,w,dtype=np.float32):
 v=np.empty(len(a)*w,dtype=dtype);a.foreach_get(attr,v);return hashlib.sha256(v.tobytes()).hexdigest()
def body_snap():
 o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data
 return {'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'uv':sha(m.uv_layers['NativeUV'].data,'uv',2),'material_indices':sha(m.polygons,'material_index',1,np.int32),'materials':[q.name for q in m.materials],'attrs':{a.name:sha(a.data,'color',4)for a in m.color_attributes},'keys':{k.name:(sha(k.data,'co',3),k.value,k.relative_key.name)for k in m.shape_keys.key_blocks},'matrix':[list(x)for x in o.matrix_world]}

def eye_snap():
 r={}
 for o in sorted(bpy.data.collections['RED LOTUS • editable character'].all_objects,key=lambda o:o.name):
  if not o.name.startswith('V244 native isolated'):continue
  m=o.data
  r[o.name]={'vertices':len(m.vertices),'faces':len(m.polygons),'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'UV':sha(m.uv_layers['NativeUV'].data,'uv',2),'material_indices':sha(m.polygons,'material_index',1,np.int32),'matrix':[list(x)for x in o.matrix_world]}
 return r
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v267.blend'));a=body_snap();old=eye_snap()
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v268.blend'));b=body_snap();new=eye_snap()
assert a==b and len(a['keys'])-1==47 and old==new and len(new)==4
for name in ['V246 native iris radial microstructure','V245 independent native cornea • refractive layer']:
 assert bpy.data.materials[name].use_fake_user
report={'47_body_face_shapes_topology_UV_material_attributes_exact':True,'four_eye_native_mesh_geometry_UV_transforms_and_topology_exact':True,'native_eye_fingerprints':new,'old_two_materials_recoverable':True}
(R/'eye-native-invariant-v268.json').write_text(json.dumps(report,indent=2))
print(report)
