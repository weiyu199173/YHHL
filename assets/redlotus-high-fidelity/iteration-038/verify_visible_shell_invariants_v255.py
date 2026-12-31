"""Verify actual native visible shell geometry and original data across material-only edit."""
import bpy,array,hashlib,json
from pathlib import Path
R=Path.cwd();name='V38 dense anatomical sculpted flexible suit shell'
def arr(d,p,n,t='f'):
 a=array.array(t,[0])*n;d.foreach_get(p,a);return hashlib.sha256(a.tobytes()).hexdigest()
def snap(v):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'));o=bpy.data.objects[name];m=o.data
 q={'vertices':len(m.vertices),'polys':len(m.polygons),'vertex_hash':arr(m.vertices,'co',len(m.vertices)*3),'edge_indices':arr(m.edges,'vertices',len(m.edges)*2,'i'),'corner_indices':arr(m.loops,'vertex_index',len(m.loops),'i'),'poly_material_slots':arr(m.polygons,'material_index',len(m.polygons),'i'),'poly_loop_start':arr(m.polygons,'loop_start',len(m.polygons),'i'),'poly_loop_total':arr(m.polygons,'loop_total',len(m.polygons),'i'),'uv':{u.name:arr(u.data,'uv',len(u.data)*2)for u in m.uv_layers},'colors':{x.name:arr(x.data,'color',len(x.data)*4)for x in m.color_attributes},'matrix':[list(r)for r in o.matrix_world],'modifiers':[(x.name,x.type,x.show_viewport,x.show_render)for x in o.modifiers]}
 if m.shape_keys:q['keys']={k.name:{'value':k.value,'coordinates':arr(k.data,'co',len(k.data)*3)}for k in m.shape_keys.key_blocks}
 return q,[x.name for x in m.materials]
a,ma=snap(254);b,mb=snap(255);assert a==b,'actual native shell geometry/UV changed';assert len(ma)==len(mb) and sum(x!=y for x,y in zip(ma,mb))==1
d={'source':'V254','candidate':'V255','actual_native_shell_geometry_equal':True,'material_slots_before':ma,'material_slots_after':mb,'exact_geometry_and_original_attr_fingerprint':a}

# Read the exact native attribute linked by the original visible shell color graph.
o=bpy.data.objects[name];c=o.data.color_attributes['CostumeColor'];dom=[v.color[0]-max(v.color[1],v.color[2]) for v in c.data];mask=[min(1.,max(0.,(x-.025)/(.14-.025))) for x in dom]
mat=o.data.materials[0];pr=mat.node_tree.nodes.get('Principled BSDF');channels={k:pr.inputs[k].links[0].from_node.name for k in ('Base Color','Roughness','Metallic','Coat Weight','Coat Roughness','Specular IOR Level','Normal')}
assert channels['Base Color']=='V255 deeper ruby selective albedo' and channels['Roughness']=='V255 local red roughness'
d['actual_native_chroma_mask']={'vertices':len(mask),'full_coverage':sum(x>.99999 for x in mask),'partial_coverage':sum(0.00001<x<.99999 for x in mask),'protected_zero':sum(x<=.00001 for x in mask),'actual_red_dominance_range':[min(dom),max(dom)]};d['actual_linked_shader_channels']=channels
(R/'visible-shell-invariants-v255.json').write_text(json.dumps(d,indent=2));print(d)
