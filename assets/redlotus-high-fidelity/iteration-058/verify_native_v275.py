"""Independent reopened native body/cards proof including previous shape values,
UV, old attrs/materials and exact evaluated counts when suppressing lower cards."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd()
def sha(d,a,w,dt=np.float32):
 v=np.empty(len(d)*w,dt);d.foreach_get(a,v);return hashlib.sha256(v.tobytes()).hexdigest()
def mesh(o):
 m=o.data;return {'verts':sha(m.vertices,'co',3),'edges':sha(m.edges,'vertices',2,np.int32),'loops':sha(m.loops,'vertex_index',1,np.int32),'material_ids':sha(m.polygons,'material_index',1,np.int32),'uv':{x.name:sha(x.data,'uv',2)for x in m.uv_layers},'attrs':{x.name:sha(x.data,'color',4)for x in m.color_attributes},'keys':{k.name:(sha(k.data,'co',3),k.value,k.relative_key.name)for k in m.shape_keys.key_blocks}if m.shape_keys else {},'mat_names':[x.name for x in m.materials],'world':[[float(x)for x in r]for r in o.matrix_world]}
def snapshot(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'));body=bpy.data.objects['Continuous organic body and flexible suit'];o=bpy.data.objects['Independent lashes'];return mesh(body),mesh(o)
a,c=snapshot(274);b,d=snapshot(275);assert a==b and c==d and len(a['keys'])-1==49 and len(c['keys'])-1==21
o=bpy.data.objects['Independent lashes'];m=o.data;attr=m.attributes['V275 suppress only original lower eyelash cards'];assert attr.domain=='FACE'and attr.data_type=='BOOLEAN';flags=np.empty(len(attr.data),bool);attr.data.foreach_get('value',flags)
j=json.load(open(R/'lash-card-inventory-v274.json'));ids=sorted(x for comp in j['connected_components']if comp['faces']==44 for x in comp['face_ids']);assert np.flatnonzero(flags).tolist()==ids
mod=o.modifiers['V275 reversible hide lower cards ONLY']
def ev(enabled):
 mod.show_viewport=enabled;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ob=o.evaluated_get(dg);me=ob.to_mesh();out=[len(me.vertices),len(me.polygons)];ob.to_mesh_clear();return out
assert ev(True)==[130,96] and ev(False)==[250,184];ev(True)
(R/'native-invariant-v275.json').write_text(json.dumps({'body_native_surface_and_all_hashes_equal':True,'body_shape_keys':49,'body_color_attributes':len(a['attrs']),'original_lash_card_native_geometry_and_keys_equal':True,'original_card_shape_keys':21,'mask_only_88_real_lower_card_faces':True,'evaluated_enabled':[130,96],'evaluated_disabled':[250,184],'original_materials_equal':True,'body_hashes':a,'card_hashes':c},indent=2))
