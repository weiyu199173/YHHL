import bpy
bpy.ops.wm.open_mainfile(filepath='recovered-master-v265.blend')
m=bpy.data.objects['Continuous organic body and flexible suit'].data.materials[1]
print(m.name)
for n in m.node_tree.nodes:
 print(n.name,n.type,n.label,[(i.name,(list(i.default_value) if hasattr(i.default_value,'__len__') and not isinstance(i.default_value,str) else i.default_value))for i in n.inputs if hasattr(i,'default_value') and not i.is_linked])
 if n.type=='VALTORGB':print([(e.position,list(e.color))for e in n.color_ramp.elements])
for l in m.node_tree.links:print('LINK',l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
