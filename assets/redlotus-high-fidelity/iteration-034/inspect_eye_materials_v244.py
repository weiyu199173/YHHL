import bpy,json
o=bpy.data.objects['Separate organic eyes'];print('SLOTS',[(i,m.name)for i,m in enumerate(o.data.materials)])
for m in o.data.materials:
 print(m.name,m.diffuse_color[:],m.surface_render_method,m.use_nodes)
 if not m.use_nodes:continue
 for n in m.node_tree.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_GLASS','BSDF_TRANSPARENT','MIX_SHADER','FRESNEL','OUTPUT_MATERIAL'):
   print(n.name,n.type,[(i.name,str(i.default_value[:])if hasattr(getattr(i,'default_value',None),'__len__')else getattr(i,'default_value',None))for i in n.inputs if not i.is_linked and hasattr(i,'default_value')])
 for l in m.node_tree.links:print(l.from_node.name,l.from_socket.name,'=>',l.to_node.name,l.to_socket.name)
