import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v197.blend'));s=bpy.context.scene
for o in s.objects:
 if o.hide_render or o.type!='MESH' or 'eye' not in o.name.lower():continue
 print(o.name,[(m.name,[(n.name,n.type) for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','TEX_IMAGE')]) for m in o.data.materials if m and m.use_nodes])
 if o.name=='Separate organic eyes':
  for mat in o.data.materials:
   print(mat.name)
   n=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   for k in ['Roughness','Specular IOR Level','Coat Weight','Coat Roughness','IOR','Base Color']:
    i=n.inputs[k];v=i.default_value;print(k,list(v) if not isinstance(v,(float,int)) else v,[(l.from_node.name,l.from_socket.name) for l in i.links])
im=bpy.data.images['brown_eye.png'];(R/'cc0-native-eye-inspection.png').write_bytes(im.packed_file.data)
eye=s.objects['Separate organic eyes'];print('MESH UV',[(x.name,len(x.data)) for x in eye.data.uv_layers],flush=True)
for mat in eye.data.materials:
 for n in mat.node_tree.nodes:
  if n.type=='TEX_IMAGE': print(n.name,n.image.name,[(l.from_node.name,l.from_socket.name) for l in n.inputs['Vector'].links],flush=True)
