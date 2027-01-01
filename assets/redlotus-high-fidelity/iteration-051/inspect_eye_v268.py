import bpy,json
from pathlib import Path
R=Path.cwd()
for m in [bpy.data.materials['V246 native iris radial microstructure'],bpy.data.materials['V245 independent native cornea • refractive layer']]:
 print('MAT',m.name)
 for n in m.node_tree.nodes:
  print(n.name,n.label,n.type, [(i.name, str(i.default_value[:] if hasattr(i.default_value,'__len__') else i.default_value)) for i in n.inputs if hasattr(i,'default_value') and not i.is_linked])
 for l in m.node_tree.links:print(l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
for o in bpy.data.objects:
 if o.name.startswith('V244 native isolated'):print('OBJECT',o.name,len(o.data.vertices),[m.name for m in o.data.materials])
