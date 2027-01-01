"""Protect source deep eye socket topology in its original coordinates.
This handles near-coincident source triangles in an invisible region; leave
the actual forward eyelid radial correction and outer face intact."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
import os
R=Path.cwd();D=R/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'));s=bpy.data.scenes['A_female_base | source-only baseline'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'neutral head subset'in o.name)
a=np.load(D/'lid-corrected-verts-private.npz');P=a['source']*1000;Q=a['vertices']*1000
def sm(a,b,t):
 f=np.clip((t-a)/(b-a),0,1);return f*f*(3-2*f)
def eval(v):
 for q,p in zip(h.data.vertices,v/1000):q.co=p
 h.data.update();bpy.context.view_layer.update();o=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh();m.calc_loop_triangles();p=[v.co.copy()for v in m.vertices];t=[tuple(q.vertices)for q in m.loop_triangles];o.to_mesh_clear();b=BVHTree.FromPolygons(p,t,all_triangles=True,epsilon=0)
 pairs={(i,j)for i,j in b.overlap(b)if i<j and not set(t[i]).intersection(t[j])}
 return pairs,np.asarray([list(x)for x in p])*1000,np.asarray(t)
base,_,t=eval(P);before,_,_=eval(Q)
x,y,z=P.T;x=abs(x);z=abs(z);out=[]
variants=[(4,9,17,22,42,49,12,21,22,36),(2,6,12,18,45,54,18,28,27,44),(0,4,8,15,48,60,24,34,35,52)]
best=None
for p in variants:
 ym,yf,xmi,xf,xmax,xo,zf,zo,ymax,yo=p
 w=sm(ym,yf,y)*sm(xmi,xf,x)*(1-sm(xmax,xo,x))*(1-sm(zf,zo,z))*(1-sm(ymax,yo,y))
 v=Q+(P-Q)*w[:,None];v[w==1]=P[w==1]
 pairs,pts,_=eval(v);new=pairs-base
 r={'bounds_mm':p,'pairs':len(pairs),'new':len(new),'removed':len(base-pairs),'fully_frozen_vertices':int((w==1).sum()),'max_delta_mm':float(np.linalg.norm(v-Q,axis=1).max())}
 r['new_regions']={'deep_orbit':0,'other':0}
 for i,j in new:
  c=pts[t[[i,j]]].reshape(-1,3).mean(0);r['new_regions']['deep_orbit'if c[1]>8 and 15<abs(c[0])<45 and abs(c[2])<20 else 'other']+=1
 out.append(r);print(r,flush=True)
 if best is None or r['new']<best[0]:best=(r['new'],v,r)
 if r['new']==0:break
if best[0]>len(before-base):best=(len(before-base),Q,{'retained_lid_candidate':True,'pairs':len(before),'new':len(before-base),'removed':len(base-before)})
np.savez_compressed(D/'final-verts-private.npz',vertices=best[1]/1000,source=P/1000)
json.dump({'baseline_pairs':len(base),'before_pairs':len(before),'before_new':len(before-base),'trials':out,'selected':best[2]},open(D/'deep-orbit-freeze-audit.json','w'),indent=2)
print('CHOSEN',best[2])
