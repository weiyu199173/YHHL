"""Alternative V278: slightly larger, still uniformly scaled independent
eyeballs with a correspondingly supported wider almond aperture. No
anisotropic scaling; no previous rejected face; new candidate only.
Actual head contact and visibility checked against V277 original."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'fitted female head'in o.name)
p=np.array([q.co[:]for q in h.data.vertices])*1000
q=np.load(D/'relaxed_profile_hold-geometry.npz')['vertices']*1000
eyes=[]
for o in s.objects:
 if o.type=='MESH'and 'eye.'in o.name:
  a=np.array([vv.co[:]for vv in o.data.vertices])*1000;w=np.array([(o.matrix_world@vv.co)[:]for vv in o.data.vertices])*1000
  c=(w.min(0)+w.max(0))/2;lc=(a.min(0)+a.max(0))/2
  o.data.calc_loop_triangles();tri=[tuple(t.vertices)for t in o.data.loop_triangles]
  eyes.append((o,a,w,c,lc,tri))
h.data.calc_loop_triangles();T=np.array([t.vertices[:]for t in h.data.loop_triangles]);E=np.array([e.vertices[:]for e in h.data.edges])
def smooth(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return u*u*(3-2*u)
def candidate(scl):
 v=q.copy()
 for o,a,w,c,lc,tri in eyes:
  d=q-c;r=np.linalg.norm(d,axis=1);x,y,z=d.T
  wt=(1-smooth(13.2,21.2,r))*(1-smooth(2.,6.,y))
  # Source contact shell preserved by same single uniform scale, outer skin
  # blends smoothly, posterior eye socket from V277 remains fixed.
  v+=d*(scl-1.)*wt[:,None]
 return v
def measure(v,scl):
 for vv,pos in zip(h.data.vertices,v/1000):vv.co=pos
 h.data.update();bpy.context.view_layer.update();ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 pts=np.array([vv.co[:]for vv in m.vertices])*1000;tr=np.array([t.vertices[:]for t in m.loop_triangles]);ev.to_mesh_clear()
 b=BVHTree.FromPolygons([Vector(z)for z in pts],tr.tolist(),all_triangles=True,epsilon=0)
 pairs={(i,j)for i,j in b.overlap(b)if i<j and not set(tr[i]).intersection(tr[j])}
 eb=[]
 for o,a,w,c,lc,tri in eyes:
  ww=c+(w-c)*scl;eb.append(BVHTree.FromPolygons([Vector(z)for z in ww],tri,all_triangles=True,epsilon=0))
 ex=np.arange(-50,50.01,.25);ez=np.arange(-13,17.01,.25);vis=np.zeros((len(ez),len(ex)),bool)
 for i,z in enumerate(ez):
  for j,x in enumerate(ex):
   orig=Vector((x,-120,z));di=Vector((0,1,0));head,_,_,hd=b.ray_cast(orig,di,200);ed=min([r[3]for r in [e.ray_cast(orig,di,200)for e in eb]if r[0]is not None]or[1000])
   vis[i,j]=ed<1000 and(head is None or ed<hd)
 stats=[]
 for o,a,w,c,lc,tri in eyes:
  mask=abs(ex-c[0])<17;iz,ix=np.nonzero(vis[:,mask]);xx=ex[mask][ix];zz=ez[iz];wid=xx.max()-xx.min()+.25;ht=zz.max()-zz.min()+.25
  # contact correspondence of original visible shell near sphere in A01;
  # report deviation vs desired uniformly scaled source range, no hidden gaps.
  orig=p-c;oldr=np.linalg.norm(orig,axis=1);k=(oldr>10)&(oldr<13.2)&(orig[:,1]<.5)
  newr=np.linalg.norm(v[k]-c,axis=1);dd=newr-scl*oldr[k]
  stats.append({'name':o.name,'visible_area_mm2':len(xx)*.25**2,'width_mm':float(wid),'height_mm':float(ht),'height_width_ratio':float(ht/wid),'contact_proxy_n':int(k.sum()),'radial_abs_change_p90_mm':float(np.percentile(abs(dd),90)),'max_outward_radial_error_mm':float(max(dd))})
 return pairs,pts,tr,stats
base,_,t,base_stats=measure(p,1.)
def geometry(v):
 a=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);b=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]);aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);dot=np.sum(a*b,axis=1)/np.maximum(aa*bb,1e-12);e=np.linalg.norm(v[E[:,1]]-v[E[:,0]],axis=1)/np.maximum(np.linalg.norm(p[E[:,1]]-p[E[:,0]],axis=1),1e-12)
 return {'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles':int((bb<1e-8).sum()),'edge_stretch_p1':float(np.percentile(e,1)),'edge_stretch_p99':float(np.percentile(e,99)),'edge_stretch_min':float(e.min()),'edge_stretch_max':float(e.max()),'max_displacement_mm':float(np.linalg.norm(v-p,axis=1).max())}
out={'basis':'relaxed_profile_hold new anatomy study; V277 original unmodified','baseline_pairs':len(base),'baseline_eye_scan':base_stats,'trials':[]}
for scl in [1.035,1.055,1.075]:
 v=candidate(scl);pair,pts,tr,st=measure(v,scl);assert np.array_equal(tr,t)
 regions={}
 for i,j in pair-base:
  c0=pts[t[[i,j]]].reshape(-1,3).mean(0);x,y,z=c0
  k='deep_orbit'if abs(x)>10 and y>5 and abs(z)<25 else 'other';regions[k]=regions.get(k,0)+1
 name='almond_uniform_'+str(int(round(scl*1000)))
 r={'name':name,'uniform_eye_scale':scl,'eye_stats':st,'new_pairs':len(pair-base),'removed_pairs':len(base-pair),'pairs':len(pair),'new_regions':regions,'geometry':geometry(v)}
 print(json.dumps(r),flush=True);out['trials'].append(r);np.savez_compressed(D/(name+'-geometry.npz'),vertices=v/1000,source=p/1000,eye_scale=scl)
json.dump(out,open(D/'uniform-orbit-study-audit.json','w'),indent=2)
