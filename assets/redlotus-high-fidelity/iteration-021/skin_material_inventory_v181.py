import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v181.blend'));s=bpy.context.scene
o=s.objects['Continuous organic body and flexible suit'];res=[]
for m in o.data.materials:
 if not m or not m.use_nodes:continue
 b=m.node_tree.nodes.get('Principled BSDF')
 if not b:continue
 row={'material':m.name,'inputs':{},'links':[],'nodes':[{'name':n.name,'label':n.label,'type':n.type} for n in m.node_tree.nodes]}
 for k in ['Base Color','Roughness','Subsurface Weight','Subsurface Radius','Subsurface Scale','Specular IOR Level','IOR','Coat Weight','Coat Roughness','Normal']:
  q=b.inputs.get(k)
  if q is None:continue
  try:v=list(q.default_value)
  except:v=q.default_value
  row['inputs'][k]={'value':v,'linked':q.is_linked}
  if q.is_linked:row['links'].append([k,q.links[0].from_node.name,q.links[0].from_socket.name])
 res.append(row)
(R/'skin-material-inventory-v181.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
