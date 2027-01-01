"""Preserve source internal eye sockets via rigid translation, with smooth
transition on external facial surface. Select least modified candidate that
does not introduce any new nonadjacent evaluated BVH overlap pairs.
No changes to exterior source anatomy or private reference coordinates."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
import os
R=Path.cwd();D=R/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'));s=bpy.data.scenes['A_female_base | source-only baseline'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'neutral head subset'in o.name)
a=np.load(D/'fitted-verts-private.npz');P=a['source']*1000;Q=a['vertices']*1000
src=json.load(open(R/'source-A-public-landmarks.json'));ey=json.load(open(D/'eye-translations-private.json'))
centers={1 if o['center'][0]>0 else -1:o for o in src['eye_geometry']}
delta={1 if centers[1]['name']==o['name']else -1:np.array(o['translation_m'])*1000 for o in ey}
x,y,z=P.T;sx=np.sign(x);xx=abs(x);zz=abs(z)
def sm(a,b,t):
 i=np.clip((t-a)/(b-a),0,1);return i*i*(3-2*i)
def make(param):
 ymin,yfull,xmin,xfull,xmax,xfade,zfull,zfade,ymax,yfade=param
 w=sm(ymin,yfull,y)*sm(xmin,xfull,xx)*(1-sm(xmax,xfade,xx))*(1-sm(zfull,zfade,zz))*(1-sm(ymax,yfade,y))
 shifts=np.array([delta[1 if q>=0 else -1]for q in sx])
 return Q+(P+shifts-Q)*w[:,None],w
def evaluate(q):
 for v,p in zip(h.data.vertices,q/1000):v.co=p
 h.data.update();bpy.context.view_layer.update();ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 pts=[v.co.copy()for v in m.vertices];tri=[tuple(t.vertices)for t in m.loop_triangles];ev.to_mesh_clear()
 b=BVHTree.FromPolygons(pts,tri,all_triangles=True,epsilon=0)
 pairs={(i,j)for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j])}
 return pairs
base=evaluate(P);original=evaluate(Q)
variants=[(3,9,17,23,38,48,12,20,24,38),(0,6,13,20,43,52,17,25,28,42),(-2,5,11,18,45,55,19,30,30,48),(-5,2,8,15,48,58,24,35,35,55)]
report={'baseline_pairs':len(base),'pre_orbit_pairs':len(original),'pre_orbit_new':len(original-base),'trials':[]}
best=None
for p in variants:
 v,w=make(p);o=evaluate(v);new=len(o-base);r={'parameters_mm':p,'pairs':len(o),'new':new,'removed':len(base-o),'weight_nonzero':int((w>0).sum()),'max_delta_from_fitted_mm':float(np.max(np.linalg.norm(v-Q,axis=1)))};report['trials'].append(r);print(r,flush=True)
 if best is None or new<best[0]:best=(new,v,w,r)
 if new==0:break
# If no zero-new variant, do not claim success; preserve both.
report['selected']=best[3]
np.savez_compressed(D/'orbital-corrected-verts-private.npz',vertices=best[1]/1000,source=P/1000)
json.dump(report,open(D/'orbit-correction-audit.json','w'),indent=2);print(report,flush=True)
