"""Actual body native geometry, shape key and attribute fingerprints across optical material variants."""
import bpy,json,hashlib,array,struct,os,statistics as st
from pathlib import Path
R=Path.cwd();ver=os.environ.get('RL_VERSION','252')
def hash_array(data,prop,count,typecode='f'):
 buf=array.array(typecode,[0])*count;data.foreach_get(prop,buf);return hashlib.sha256(buf.tobytes()).hexdigest()
def inspect(v):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'));o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
 d={'native_vertices':hash_array(m.vertices,'co',len(m.vertices)*3),'edge_vertices':hash_array(m.edges,'vertices',len(m.edges)*2,'i'),'loop_vertex_index':hash_array(m.loops,'vertex_index',len(m.loops),'i'),'poly_material_index':hash_array(m.polygons,'material_index',len(m.polygons),'i'),'poly_loop_start':hash_array(m.polygons,'loop_start',len(m.polygons),'i'),'poly_loop_total':hash_array(m.polygons,'loop_total',len(m.polygons),'i'),'native_uv':hash_array(m.uv_layers['NativeUV'].data,'uv',len(m.loops)*2),'object_matrix':[list(r) for r in o.matrix_world],'modifiers':[(q.name,q.type,q.show_viewport,q.show_render)for q in o.modifiers],'shape_keys':{k.name:{'actual_coords_sha':hash_array(k.data,'co',len(k.data)*3),'value':k.value,'relative':k.relative_key.name}for k in ks},'color_attrs':{a.name:hash_array(a.data,'color',len(a.data)*4)for a in m.color_attributes}}
 a={}
 if v!='250':
  skin={i for p in m.polygons if p.material_index==1 for i in p.vertices};lip=m.color_attributes['MakeupMasksV11'];zone=m.color_attributes['V251 native face optical zones'];core=[i for i in skin if lip.data[i].color[1]>=.42];suit=set(range(len(m.vertices)))-skin
  assert max(zone.data[i].color[3] for i in core)<1e-6
  assert max(max(abs(v)for v in zone.data[i].color)for i in suit)<1e-6
  a={'native_skin_vertices':len(skin),'actual_lip_core_vertices_protected':len(core),'actual_lip_core_max_coverage':max(zone.data[i].color[3] for i in core),'actual_suit_only_vertices':len(suit),'actual_suit_max_mask':max(max(abs(v)for v in zone.data[i].color)for i in suit),'actual_optical_coverage_nonzero':sum(zone.data[i].color[3]>.05 for i in skin)}
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());em=e.to_mesh(preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());c=em.color_attributes['V251 native face optical zones'];a['actual_evaluated_attr_domain']=c.domain;a['actual_evaluated_attr_vertices']=len(c.data);a['actual_evaluated_positive_coverage']=sum(q.color[3]>.05 for q in c.data);e.to_mesh_clear()
  mat=m.materials[1];pr=mat.node_tree.nodes['Principled BSDF'];a['actual_material_name']=mat.name;a['actual_linked_shader_channels']={k:pr.inputs[k].links[0].from_node.name for k in ['Base Color','Roughness','Normal','Subsurface Weight','Subsurface Scale']}
 return d,a
x,_=inspect('250');y,a=inspect(ver);old=y.pop('color_attrs');xo=x.pop('color_attrs')
assert x==y,'body geometry or morph changed'
assert all(old[k]==v for k,v in xo.items()),'original native attribute changed'
a.update({'baseline':'V250','candidate':'V'+ver,'actual_native_body_geometry_and_morph_equal':True,'actual_unchanged_old_color_attrs':list(xo),'actual_new_color_attrs':sorted(set(old)-set(xo)),'actual_native_geometry_fingerprint':x,'actual_old_attribute_fingerprints':xo})
(R/f'body-skin-invariants-v{ver}.json').write_text(json.dumps(a,indent=2));print({k:v for k,v in a.items() if k not in ['actual_native_geometry_fingerprint','actual_old_attribute_fingerprints']})
