import bpy
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v184.blend'));s=bpy.context.scene
ob=s.objects['V38 dense anatomical sculpted flexible suit shell']
print('shell mats',[(m.name) for m in ob.data.materials])
for m in ob.data.materials:
 print(m.name)
 for n in m.node_tree.nodes:
  if n.type in ('MAP_RANGE','BUMP','TEX_NOISE','MATH','VERTEX_COLOR'):
   print(n.name,n.type,[(i.name,[(l.from_node.name,l.from_socket.name) for l in i.links] if i.is_linked else (float(i.default_value) if isinstance(i.default_value,(float,int)) else str(i.default_value))) for i in n.inputs],getattr(n,'layer_name',None))
 print([(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
print('attr',[(a.name,a.domain,a.data_type) for a in ob.data.attributes])
