import bpy,numpy as np,hashlib,json
from pathlib import Path
R=Path.cwd();study=json.load(open('directional-surface-study-v264.json'));names=[x['object'] for x in study['actual_target_meshes']]
def sha(arr,attr,n,dtype=np.float32):
 a=np.empty(len(arr)*n,dtype=dtype);arr.foreach_get(attr,a);return hashlib.sha256(a.tobytes()).hexdigest()
def material_state(m):
 n=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
 return {'name':m.name,'users':m.users,'color':list(n.inputs['Base Color'].default_value),'roughness':n.inputs['Roughness'].default_value,'specular':n.inputs['Specular IOR Level'].default_value,'anisotropic':n.inputs['Anisotropic'].default_value,'rotation':n.inputs['Anisotropic Rotation'].default_value,'coat':n.inputs['Coat Weight'].default_value,'nodes':[(q.name,q.type) for q in m.node_tree.nodes],'links':[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in m.node_tree.links]}
def snapshot(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 objs={}
 for n in names:
  o=bpy.data.objects[n];m=o.data
  geo={'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'smooth':sha(m.polygons,'use_smooth',1,np.bool_),'faces_materials':sha(m.polygons,'material_index',1,np.int32),'matrix':[list(v)for v in o.matrix_world],'keys':None if not m.shape_keys else [k.name for k in m.shape_keys.key_blocks]}
  uv={u.name:sha(u.data,'uv',2)for u in m.uv_layers}
  objs[n]={'geometry':geo,'uv':uv,'material':m.materials[0].name,'active_render_uv':[u.name for u in m.uv_layers if u.active_render]}
 orig={n:material_state(bpy.data.materials[n]) if bpy.data.materials.get(n) else None for n in json.load(open('directional-map-provenance-v264.json'))['families']}
 return objs,orig
a,ma=snapshot(263);b,mb=snapshot(264)
# Blender omits zero-user materials on save. Verify absent originals were
# exclusively used by the selected target objects; still-used originals remain
# unchanged. Complete original definitions remain in immutable V263 baseline.
retained=[];unused=[]
for name,m in ma.items():
 target_users=sum(x['material']==name for x in a.values())
 if mb[name] is None:
  assert m['users']==target_users,(name,m['users'],target_users)
  unused.append(name)
 else:
  assert {k:v for k,v in m.items()if k!='users'}=={k:v for k,v in mb[name].items()if k!='users'}
  assert m['users']-mb[name]['users']==target_users
  retained.append(name)
records=[]
for x in study['actual_target_meshes']:
 n=x['object'];old=a[n];new=b[n]
 assert old['geometry']==new['geometry'] and not old['uv'] and new['material']==x['new_material']
 assert new['uv']=={'V264 longitudinal groom UV':x['uv_sha256']} and new['active_render_uv']==['V264 longitudinal groom UV']
 records.append({'object':n,'actual_native_geometry_hashes_equal':True,'actual_uv_sha256':new['uv']['V264 longitudinal groom UV'],'old_original_material':old['material'],'new_material':new['material']})
result={'actual_native_geometry_equal':len(records),'actual_new_uv_hashes_match_authored':len(records),'original_materials_still_used_unchanged':retained,'original_materials_exclusively_targeted_and_unused_after_save':unused,'original_material_definitions_from_V263':ma,'records':records}
json.dump(result,open('native-directional-invariant-v264.json','w'),indent=2);print({k:v for k,v in result.items()if k!='records'})
