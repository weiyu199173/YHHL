import bpy,json
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v250.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];m=body.data
d={'object':body.name,'matrix':[list(x) for x in body.matrix_world],'vertices':len(m.vertices),'polys':len(m.polygons),'attrs':[{'name':a.name,'domain':a.domain,'type':a.data_type,'count':len(a.data)}for a in m.attributes],'mats':[]}
for i,ma in enumerate(m.materials):
 if not ma:continue
 q={'index':i,'name':ma.name,'poly_count':sum(p.material_index==i for p in m.polygons),'nodes':[],'links':[]}
 if ma.use_nodes:
  for n in ma.node_tree.nodes:
   r={'name':n.name,'type':n.bl_idname,'label':n.label,'inputs':{}}
   for s in n.inputs:
    if s.is_linked:continue
    try:
     v=s.default_value;r['inputs'][s.name]=list(v) if hasattr(v,'__len__') and not isinstance(v,str) else v if isinstance(v,(int,float,str,bool)) else str(v)
    except:pass
   for attr in ('attribute_name','operation','blend_type','noise_dimensions','image','uv_map'):
    if hasattr(n,attr):
     v=getattr(n,attr);r[attr]=v.name if hasattr(v,'name') else v
   q['nodes'].append(r)
  q['links']=[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in ma.node_tree.links]
 d['mats'].append(q)
Path('skin-inventory-v251.json').write_text(json.dumps(d,indent=2));print([(x['index'],x['name'],x['poly_count'],len(x['nodes']))for x in d['mats']]);print(d['attrs'])
