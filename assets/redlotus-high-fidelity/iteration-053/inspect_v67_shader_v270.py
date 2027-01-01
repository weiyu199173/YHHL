import bpy
m=bpy.data.materials['V264 groom aligned | V67 natural swept warm auburn ridge volume']
print('MAT',m.name)
for n in m.node_tree.nodes:
 print(n.name,n.type,[(i.name, str(i.default_value[:]if hasattr(i.default_value,'__len__')else i.default_value))for i in n.inputs if hasattr(i,'default_value')and not i.is_linked])
for l in m.node_tree.links:print(l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
