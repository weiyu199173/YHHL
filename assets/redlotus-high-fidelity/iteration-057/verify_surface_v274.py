"""Independent native surface proof: only a new point color field and copied slot 1
are allowed. All previous geometry, morphs, attributes and material assignments remain."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
R=Path.cwd()
def sha(data,attr,w,dtype=np.float32):
 v=np.empty(len(data)*w,dtype=dtype);data.foreach_get(attr,v);return hashlib.sha256(v.tobytes()).hexdigest()
def serial(v):
 if isinstance(v,(str,bool,int,float)):return v
 try:return list(v)
 except:return str(v)
def mat_snapshot(ma):
 nt=ma.node_tree;d={}
 for n in nt.nodes:
  a={'label':n.label,'type':n.type,'inputs':[[i.name,serial(i.default_value)]for i in n.inputs if hasattr(i,'default_value')]}
  if n.type=='TEX_IMAGE':a['image']=n.image.name if n.image else None
  if n.type=='VERTEX_COLOR':a['layer']=n.layer_name
  if hasattr(n,'operation'):a['operation']=n.operation
  if hasattr(n,'blend_type'):a['blend_type']=n.blend_type
  if n.type=='VALTORGB':a['ramp']=[[x.position,list(x.color)]for x in n.color_ramp.elements]
  d[n.name]=a
 return hashlib.sha256(json.dumps({'nodes':d,'links':sorted((l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in nt.links)},sort_keys=True).encode()).hexdigest()
def snap(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'));o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data
 old=bpy.data.materials['V266 skin • locally balanced atlas complexion']
 return dict(verts=sha(m.vertices,'co',3),edges=sha(m.edges,'vertices',2,np.int32),loop=sha(m.loops,'vertex_index',1,np.int32),uv=sha(m.uv_layers['NativeUV'].data,'uv',2),material_assignments=sha(m.polygons,'material_index',1,np.int32),material_names=[x.name for x in m.materials],attrs={a.name:sha(a.data,'color',4) for a in m.color_attributes},keys={k.name:(sha(k.data,'co',3),k.value,k.relative_key.name) for k in m.shape_keys.key_blocks},matrix=[list(x)for x in o.matrix_world],old_material_sha256=mat_snapshot(old),old_material_fake_user=old.use_fake_user)
a=snap(273);b=snap(274);attrs=b.pop('attrs');oldattrs=a.pop('attrs');names0=a.pop('material_names');names1=b.pop('material_names');af=a.pop('old_material_fake_user');bf=b.pop('old_material_fake_user')
assert a==b and all(attrs[k]==v for k,v in oldattrs.items()) and set(attrs)-set(oldattrs)=={'V274 native upper lower vermilion optical weights'}
assert len(names0)==len(names1) and all(x==y for i,(x,y)in enumerate(zip(names0,names1))if i!=1)and names1[1].startswith('V274 skin')and bf
(R/'surface-invariant-v274.json').write_text(json.dumps({'old_native_geometry_uv_shape_keys_and_material_index_equal':True,'old_shape_keys_equal':len(a['keys'])-1,'old_attributes_equal':len(oldattrs),'new_attribute_sha256':attrs['V274 native upper lower vermilion optical weights'],'old_material_graph_sha256_equal':a['old_material_sha256'],'old_material_recoverable':bf,'slot1_before':names0[1],'slot1_after':names1[1],'other_material_slots_equal':True,'native_surface_hashes':a},indent=2))
