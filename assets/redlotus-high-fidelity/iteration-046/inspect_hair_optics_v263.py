import bpy,json
bpy.ops.wm.open_mainfile(filepath='recovered-master-v263.blend')
for name in ('V165 dark burgundy surface tress core','V25 long wine locks inner shadow','V234 physical keratin blend 41','V234 physical keratin blend 06'):
 m=bpy.data.materials[name];print(name,m.users)
 for n in m.node_tree.nodes:
  print(n.name,n.type,[(i.name,str(i.default_value)[:120],i.is_linked) for i in n.inputs if hasattr(i,'default_value') and (not i.is_linked or i.name=='Base Color')])
for o in [bpy.data.objects['V165 independent rear flowing supported burgundy lock 4'],bpy.data.objects['V25 high gathered individually tapering wavy lock 02 coherent c']]:
 print(o.name,[u.name for u in o.data.uv_layers])
