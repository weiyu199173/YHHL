import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'));char=bpy.data.collections['RED LOTUS • editable character'];out=[]
for o in char.all_objects:
 n=o.name.lower()
 if not (n.startswith('v249 ') or n.startswith('v250 ') or any(k in n for k in ('lid edge','lid margin','waterline','lid rim','canthus','tearline','lid contour','lash line','lacrimal','eyelid'))):continue
 if o.type not in ('MESH','CURVE'):continue
 mat=[]
 for m in o.data.materials:
  if not m:continue
  nd=m.node_tree.nodes if m.node_tree else [];p=next((x for x in nd if x.type=='BSDF_PRINCIPLED'),None)
  mat.append({'name':m.name,'nodes':len(nd),'basecolor':list(p.inputs['Base Color'].default_value)if p else None,'roughness':p.inputs['Roughness'].default_value if p else None,'specular':p.inputs['Specular IOR Level'].default_value if p else None})
 out.append({'object':o.name,'type':o.type,'data_name':o.data.name,'material':mat,'vertex_count':len(o.data.vertices)if o.type=='MESH'else None,'curve_splines':len(o.data.splines)if o.type=='CURVE'else None,'bevel_depth':o.data.bevel_depth if o.type=='CURVE'else None,'point_count':sum(len(s.points)+len(s.bezier_points)for s in o.data.splines)if o.type=='CURVE'else None})
(R/'eye-rim-inventory-v274.json').write_text(json.dumps(out,indent=2));print(out)
