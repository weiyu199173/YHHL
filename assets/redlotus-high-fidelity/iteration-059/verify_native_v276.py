"""Independent reopened exact native invariants for V276 eyebrow-only change."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd()
def sha(d,a,w,dt=np.float32):
 v=np.empty(len(d)*w,dt);d.foreach_get(a,v);return hashlib.sha256(v.tobytes()).hexdigest()
def mesh(o):
 m=o.data;return {'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'material_ids':sha(m.polygons,'material_index',1,np.int32),'uv':{x.name:sha(x.data,'uv',2)for x in m.uv_layers},'attrs':{x.name:sha(x.data,'color',4)for x in m.color_attributes},'keys':{k.name:(sha(k.data,'co',3),k.value,k.relative_key.name)for k in m.shape_keys.key_blocks}if m.shape_keys else {},'mat_names':[x.name for x in m.materials],'world':[[float(x)for x in r]for r in o.matrix_world]}
def digest(d):
 h=hashlib.sha256()
 for s in d.splines:
  h.update(s.type.encode());h.update(np.array([s.material_index,s.use_cyclic_u,len(s.points)],np.int32).tobytes())
  for p in s.points:h.update(np.asarray([*p.co,p.radius,p.tilt],np.float32).tobytes())
 return h.hexdigest()
def roots(d):return np.asarray([list(s.points[0].co)for s in d.splines],np.float32)
def counts(d):return [len(d.splines),sum(len(s.points)for s in d.splines)]
def props(d):return {'bevel_depth':d.bevel_depth,'bevel_resolution':d.bevel_resolution,'resolution_u':d.resolution_u,'fill_caps':d.use_fill_caps,'materials':[x.name for x in d.materials],'spline_material_indices':[s.material_index for s in d.splines],'spline_types':[s.type for s in d.splines]}
def snap(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'));body=bpy.data.objects['Continuous organic body and flexible suit'];card=bpy.data.objects['Independent lashes'];m=card.data;attr=m.attributes['V275 suppress only original lower eyelash cards'];flags=np.empty(len(attr.data),bool);attr.data.foreach_get('value',flags);dg=bpy.context.evaluated_depsgraph_get();ev=card.evaluated_get(dg);me=ev.to_mesh();evcount=[len(me.vertices),len(me.polygons)];ev.to_mesh_clear()
 brow={}
 for side in ('L','R'):
  o=bpy.data.objects[f'V267 natural groomed brow {side}'];brow[side]={'name':o.data.name,'digest':digest(o.data),'roots':roots(o.data),'count':counts(o.data),'props':props(o.data),'matrix':np.array(o.matrix_world).tolist()}
 return mesh(body),mesh(card),flags.tolist(),evcount,brow
a,c,f,e,u=snap(275);b,d,g,k,v=snap(276);assert a==b and c==d and f==g and e==k==[130,96]
out=[]
for side in u:
 old=u[side];new=v[side];bak=bpy.data.curves[old['name']]
 assert digest(bak)==old['digest'] and bak.use_fake_user and np.array_equal(old['roots'],new['roots']) and old['count']==new['count'] and old['props']==new['props'] and old['matrix']==new['matrix']
 out.append({'side':side,'original_curve_data_recoverable':bak.name,'original_digest_equal':digest(bak),'new_curve_data':new['name'],'new_digest':new['digest'],'root_coordinates_exactly_equal':len(old['roots']),'fiber_and_control_counts':new['count'],'material_indices_and_curve_settings_equal':True})
(R/'native-invariant-v276.json').write_text(json.dumps({'body_original_native_and_all_49_shapes_10_attrs_equal':True,'native_old_lash_card_data_and_V275_mask_equal':True,'old_lash_card_evaluated_counts':e,'brows':out,'native_body_hashes':a,'native_card_hashes':c},indent=2))
