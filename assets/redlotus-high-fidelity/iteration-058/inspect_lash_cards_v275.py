import bpy,json,numpy as np
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'));o=bpy.data.objects['Independent lashes'];m=o.data;P=np.array([o.matrix_world@v.co for v in m.vertices]);neighbors={i:set()for i in range(len(P))}
for e in m.edges:a,b=e.vertices;neighbors[a].add(b);neighbors[b].add(a)
left=set(neighbors);cs=[]
while left:
 k=min(left);todo=[k];comp=set()
 while todo:
  i=todo.pop()
  if i in comp:continue
  comp.add(i);todo.extend(neighbors[i]-comp)
 left-=comp;ids=sorted(comp);pp=P[ids];pol=[p.index for p in m.polygons if set(p.vertices)<=comp];cs.append({'vertex_ids':ids,'face_ids':pol,'vertices':len(ids),'faces':len(pol),'actual_world_bounds_mm':(1000*np.array([pp.min(0),pp.max(0)])).tolist(),'actual_mean_world_mm':(pp.mean(0)*1000).tolist()})
ma=m.materials[0];nodes=[{'name':n.name,'type':n.type,'image':n.image.name if n.type=='TEX_IMAGE'and n.image else None}for n in ma.node_tree.nodes];links=[[l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name]for l in ma.node_tree.links]
out={'object':o.name,'native_vertices':len(P),'mesh_polygons':len(m.polygons),'connected_components':cs,'material':ma.name,'shader_nodes':nodes,'shader_links':links,'modifiers':[x.name for x in o.modifiers],'shape_keys':[x.name for x in m.shape_keys.key_blocks]if m.shape_keys else []}
(R/'lash-card-inventory-v274.json').write_text(json.dumps(out,indent=2));print([(c['vertices'],c['faces'],c['actual_world_bounds_mm'])for c in cs]);print(nodes,links)
