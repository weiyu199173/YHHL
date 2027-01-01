import bpy
for name in ['V234 physical keratin blend 23','V234 physical keratin blend 24','V234 physical keratin blend 25','V234 physical keratin blend 26','V234 physical keratin blend 27']:
 m=bpy.data.materials[name];print('MAT',name)
 for n in m.node_tree.nodes:
  print(n.name,n.type,[(i.name,str(i.default_value[:]if hasattr(i.default_value,'__len__')else i.default_value))for i in n.inputs if hasattr(i,'default_value')and not i.is_linked])
 for l in m.node_tree.links:print(l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
