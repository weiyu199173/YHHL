import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
R=Path.cwd();o=bpy.data.objects['Separate organic eyes'];me=o.data
P=np.array([o.matrix_world@v.co for v in me.vertices])
print('mesh',o.name,P.shape,'polygons',len(me.polygons),'modifiers',[(m.name,m.type)for m in o.modifiers])
print('matrix',o.matrix_world)
print('uvs',[(v.name,len(v.data))for v in me.uv_layers])
# connected mesh components by vertex adjacency
from collections import defaultdict
adj=defaultdict(list)
for e in me.edges:
 a,b=e.vertices;adj[a].append(b);adj[b].append(a)
seen=set();groups=[]
for i in range(len(P)):
 if i in seen:continue
 st=[i];g=[];seen.add(i)
 while st:
  j=st.pop();g.append(j)
  for k in adj[j]:
   if k not in seen:seen.add(k);st.append(k)
 groups.append(g)
out=[]
for g in groups:
 a=P[g];c=a.mean(axis=0)
 f=lambda x:[float(v)for v in x]
 print('group',len(g),'min',f(a.min(0)),'max',f(a.max(0)),'mean',f(c),'front',f(a[a[:,1].argmin()]))
 out.append({'indices':g,'min':f(a.min(0)),'max':f(a.max(0)),'mean':f(c),'front':f(a[a[:,1].argmin()])})
(R/'eye-optics-inventory-v244.json').write_text(json.dumps({'components':out,'vertex_coords':P.tolist()},indent=2))
