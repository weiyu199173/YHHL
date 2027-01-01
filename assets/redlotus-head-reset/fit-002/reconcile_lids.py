"""Technical fit check: preserve actual eye-surface proximity while retaining
new head shape. Do not enlarge independent eyeball or invent a new eyelid.
Optimize bounded applied corrections against actual source contact distances
and nonadjacent evaluated BVH overlaps. Source hidden orbit can retain existing
intersections; no new intersections permitted if achievable."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
import os
R=Path.cwd();D=R/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'));s=bpy.data.scenes['A_female_base | source-only baseline'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'neutral head subset'in o.name)
original=np.load(D/'fitted-verts-private.npz');P=original['source']*1000;F=original['vertices']*1000;Q=np.load(D/'orbital-corrected-verts-private.npz')['vertices']*1000
src=json.load(open(R/'source-A-public-landmarks.json'));ey=json.load(open(D/'eye-translations-private.json'));eye=[]
for item in src['eye_geometry']:
 c=np.array(item['center'])*1000;delta=np.array(next(e['translation_m']for e in ey if e['name']==item['name']))*1000
 eye.append((c,delta))
def sm(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return u*u*(3-2*u)
def evaluate(q):
 for v,p in zip(h.data.vertices,q/1000):v.co=p
 h.data.update();bpy.context.view_layer.update();ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 pts=[v.co.copy()for v in m.vertices];tri=[tuple(t.vertices)for t in m.loop_triangles];ev.to_mesh_clear()
 b=BVHTree.FromPolygons(pts,tri,all_triangles=True,epsilon=0)
 pairs={(i,j)for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j])}
 return pairs,np.array([list(p)for p in pts])*1000,np.array(tri)
def proximity(q,w0=P):
 deltas=[]
 for c,d in eye:
  v=P-c;r=np.linalg.norm(v,axis=1);mask=(r>10)&(r<13.2)&(v[:,1]<.5)
  dif=np.linalg.norm(q[mask]-c-d,axis=1)-r[mask]
  deltas.extend(dif)
 return {'n':len(deltas),'mean_abs_radial_change_mm':float(np.mean(np.abs(deltas))),'p90_abs_mm':float(np.percentile(np.abs(deltas),90)),'max_outward_gap_change_mm':float(max(deltas)),'max_inward_change_mm':float(min(deltas))}
def corrected(q,rblend,rigid,orbital):
 v=q.copy()
 for c,d in eye:
  orig=P-c;dist=np.linalg.norm(orig,axis=1)
  # source tissue in contact/front of independent eyeball: maintain radial
  # distance to its translated center, allowing angular deformation.
  u=v-c-d;dr=np.linalg.norm(u,axis=1)
  target=c+d+u*(dist/np.maximum(dr,1e-9))[:,None]
  w=(1-sm(13.0,rblend,dist))*(1-sm(2.,5.,orig[:,1]))
  # blend toward rigid eyeball frame for strong contact preservation.
  target=target*(1-rigid)+(P+d)*rigid
  v=v+(target-v)*w[:,None]
  if orbital:
   # protect the measured deep orbital shell using an expanded, smoothly
   # bounded rigid domain. No change to nonorbital face.
   x,y,z=orig.T
   w=sm(1,5,y)*(1-sm(28,38,y))*(1-sm(15,23,abs(x)))*(1-sm(18,29,abs(z)))
   v=v+(P+d-v)*w[:,None]
 return v
bo,be,t=evaluate(P);qo,_,_=evaluate(Q);print('BEGIN',len(bo),len(qo),flush=True)
variants=[(16.,0.,False),(18.,.25,False),(19.,.65,True),(21.,.85,True),(23.,1.,True)]
reports=[];best=None
for p in variants:
 v=corrected(Q,*p);o,pts,tt=evaluate(v)
 info={'parameters':p,'pairs':len(o),'new':len(o-bo),'removed':len(bo-o),'contact':proximity(v),'max_delta_mm':float(np.linalg.norm(v-F,axis=1).max())}
 # Locate any new diagnostics without private target or raw images.
 groups={}
 for i,j in o-bo:
  center=pts[t[[i,j]]].reshape(-1,3).mean(0)
  group='deep_orbit'if 13<center[1]<20 and abs(center[0])>15 and abs(center[2])<15 else 'other'
  groups[group]=groups.get(group,0)+1
 info['new_regions']=groups;reports.append(info);print(info,flush=True)
 # lower new overlap count first, then strongest measured proximity with
 # modest displacement from fit. Select only geometry verified, not cosmetic.
 score=(info['new'],info['contact']['p90_abs_mm'])
 if best is None or score<best[0]:best=(score,v,info)
 if info['new']==0 and info['contact']['p90_abs_mm']<.5:break
np.savez_compressed(D/'lid-corrected-verts-private.npz',vertices=best[1]/1000,source=P/1000)
json.dump({'baseline':proximity(P),'original_fit':proximity(F),'orbital_fit':proximity(Q),'trials':reports,'selected':best[2]},open(D/'lid-contact-audit.json','w'),indent=2)
print('CHOSEN',best[2],flush=True)
