import bpy,json,numpy as np,collections
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v259.blend'))
o=bpy.data.objects['V47 independently fitted narrow high collar'];m=o.data;P=np.array([list(o.matrix_world@v.co)for v in m.vertices])
counts=collections.Counter(e for p in m.polygons for e in p.edge_keys);b=[e for e,n in counts.items()if n==1];adj={}
for i,j in b:adj.setdefault(i,[]).append(j);adj.setdefault(j,[]).append(i)
loops=[];seen=set()
for i in adj:
 if i in seen:continue
 stack=[i];q=[]
 while stack:
  j=stack.pop()
  if j in seen:continue
  seen.add(j);q.append(j);stack.extend(adj[j])
 loops.append(q)
print('mesh',len(m.vertices),len(m.edges),len(m.polygons),'matrix',o.matrix_world,'boundary loops',len(loops),'sizes',[len(q)for q in loops],'mods',[(x.name,x.type)for x in o.modifiers])
for i,q in enumerate(loops):print('loop',i,'bbox',P[q].min(0),P[q].max(0),'z mean',P[q,2].mean())
for idx in [0,1,31,63,127,128,255,256,3583]:print(idx,P[idx])
# Actual top edge ring by boundary or angular argmax with center y~.010.
theta=np.arctan2(P[:,0],-(P[:,1]-.01));ang=[]
for t in range(-180,181,15):
 delta=np.abs(np.arctan2(np.sin(theta-np.deg2rad(t)),np.cos(theta-np.deg2rad(t))))
 ids=np.where(delta<np.deg2rad(7.5))[0]
 if len(ids):
  k=max(ids,key=lambda k:P[k,2]);ang.append({'theta':t,'index':int(k),'xyz':P[k].tolist()})
print('top angular profile',json.dumps(ang,indent=2))
(R/'collar-native-boundary-v260.json').write_text(json.dumps({'source':o.name,'boundary_profiles':ang,'boundary_components':[{'indices':q,'bbox':[P[q].min(0).tolist(),P[q].max(0).tolist()]}for q in loops],'native_verts':len(P),'native_mesh_face_count':len(m.polygons),'modifiers':[(x.name,x.type)for x in o.modifiers]},indent=2))
