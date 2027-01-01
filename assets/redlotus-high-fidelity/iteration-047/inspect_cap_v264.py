import bpy,json,numpy as np
bpy.ops.wm.open_mainfile(filepath='recovered-master-v263.blend')
d=[]
for o in bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].all_objects:
 if o.type=='MESH' and o.name.startswith(('V17 true fitted','V91 anatomically fitted','V52 contoured','V67 actual outer','V165 independent rear','V25 high gathered')):
  m=o.data;v=np.array([list(o.matrix_world@q.co) for q in m.vertices]);p=m.polygons
  mat=[]
  for x in m.materials:
   n=next((i for i in x.node_tree.nodes if i.type=='BSDF_PRINCIPLED'),None) if x and x.node_tree else None
   mat.append({'name':x.name,'users':x.users,'color':list(n.inputs['Base Color'].default_value) if n else None,'roughness':n.inputs['Roughness'].default_value if n else None,'anisotropic':n.inputs['Anisotropic'].default_value if n else None,'spec':n.inputs['Specular IOR Level'].default_value if n else None,'coat':n.inputs['Coat Weight'].default_value if n else None})
  d.append({'name':o.name,'verts':len(v),'polys':len(p),'bbox':[v.min(0).tolist(),v.max(0).tolist()],'p0':v[:32].tolist(),'first_faces':[list(x.vertices)for x in p[:8]],'last_faces':[list(x.vertices)for x in p[-8:]],'uvs':[u.name for u in m.uv_layers],'keys':[k.name for k in m.shape_keys.key_blocks]if m.shape_keys else [],'materials':mat})
json.dump(d,open('cap-inventory-v264.json','w'),indent=2)
