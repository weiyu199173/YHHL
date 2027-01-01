"""Independent prediagnostic of true current eye globe/cornea materials and meshes."""
import bpy,json,numpy as np
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'))
char=bpy.data.collections['RED LOTUS • editable character']
out={'actual_eye_objects':[],'actual_materials':{}}
def serial(v):
 if isinstance(v,(str,bool,int,float)):return v
 try:return list(v)
 except:return str(v)
for o in char.all_objects:
 if not (o.type=='MESH' and 'native isolated' in o.name and any(t in o.name.lower()for t in ('cornea','globe','eye'))):continue
 names=[m.name if m else None for m in o.data.materials]
 out['actual_eye_objects'].append({'name':o.name,'vertices':len(o.data.vertices),'polygons':len(o.data.polygons),'material_names':names,'material_polygons':{str(i):sum(p.material_index==i for p in o.data.polygons)for i in range(len(names))},'uv_layers':[x.name for x in o.data.uv_layers]})
 for ma in o.data.materials:
  if not ma or ma.name in out['actual_materials']:continue
  nt=ma.node_tree;d={'nodes':[],'links':[]}
  for n in nt.nodes:
   row={'name':n.name,'label':n.label,'type':n.type,'inputs':{i.name:serial(i.default_value)for i in n.inputs if hasattr(i,'default_value')}}
   if n.type=='TEX_IMAGE':row['image']=n.image.name if n.image else None
   if n.type=='VALTORGB':row['ramp']=[[x.position,list(x.color)]for x in n.color_ramp.elements]
   if hasattr(n,'operation'):row['operation']=n.operation
   if hasattr(n,'blend_type'):row['blend_type']=n.blend_type
   d['nodes'].append(row)
  for l in nt.links:d['links'].append([l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name])
  out['actual_materials'][ma.name]=d
(R/'eye-surface-inventory-v274.json').write_text(json.dumps(out,indent=2,default=str));print([(o['name'],o['material_polygons'])for o in out['actual_eye_objects']]);print(list(out['actual_materials']))
