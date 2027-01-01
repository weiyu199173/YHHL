import bpy,numpy as np,hashlib,json
from pathlib import Path
R=Path.cwd();data=json.load(open('complexion-study-v266.json'))
def sha(a,attr,w,dtype=np.float32):
 v=np.empty(len(a)*w,dtype=dtype);a.foreach_get(attr,v);return hashlib.sha256(v.tobytes()).hexdigest()
def matstate(m):
 nt=m.node_tree
 def val(i):
  x=i.default_value
  try:return list(x)
  except TypeError:return x
 return {'nodes':{n.name:{'type':n.type,'inputs':[(i.name,val(i))for i in n.inputs if hasattr(i,'default_value')],'image':n.image.name if n.type=='TEX_IMAGE' and n.image else None,'layer_name':n.layer_name if n.type=='VERTEX_COLOR' else None}for n in nt.nodes},'links':sorted((l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in nt.links)}
def snap(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data
 g=dict(verts=sha(m.vertices,'co',3),edges=sha(m.edges,'vertices',2,np.int32),loop=sha(m.loops,'vertex_index',1,np.int32),uv=sha(m.uv_layers['NativeUV'].data,'uv',2),materials_index=sha(m.polygons,'material_index',1,np.int32),keys={k.name:(sha(k.data,'co',3),k.value,k.relative_key.name)for k in m.shape_keys.key_blocks},matrix=[list(x)for x in o.matrix_world])
 attrs={a.name:sha(a.data,'color',4)for a in m.color_attributes}
 old=matstate(bpy.data.materials[data['original_isolated_material']])
 active=matstate(m.materials[1]);return g,attrs,[x.name for x in m.materials],old,active
g1,a1,m1,old1,act1=snap(265);g2,a2,m2,old2,act2=snap(266)
assert g1==g2 and len(g1['keys'])-1==47
assert {k:v for k,v in a2.items()if k!=data['mask_name']}==a1 and a2[data['mask_name']]==data['mask_sha256']
assert m1[0]==m2[0] and m1[1]==data['original_isolated_material'] and m2[1]==data['new_material']
assert old1==old2 and act1==old1
# Copied graph retains all old nodes' input values exactly; only old Base Color
# output link is replaced. All old links into physically shading/SSS/etc stay.
assert all(act2['nodes'][k]==v for k,v in act1['nodes'].items())
removed=set(tuple(x)for x in act1['links'])-set(tuple(x)for x in act2['links'])
assert len(removed)==1 and next(iter(removed))[-2:]==('Principled BSDF','Base Color')
result={'all_47_native_shape_keys_and_geometry_equal':True,'all_existing_uv_material_index_and_color_attributes_equal':True,'new_loaded_vertex_mask_hash_matches':a2[data['mask_name']],'original_skin_graph_exactly_equal':True,'copied_shader_original_nodes_equal':len(act1['nodes']),'only_removed_previous_link':list(removed)[0],'added_nodes':sorted(set(act2['nodes'])-set(act1['nodes'])),'added_link_count':len(act2['links'])-len(act1['links'])+1,'old_13_image_hashes_checked_in_separate_audit':True,'actual_native_surface':g2}
json.dump(result,open('native-complexion-invariant-v266.json','w'),indent=2);print({k:v for k,v in result.items() if k!='actual_native_surface'})
