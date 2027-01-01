"""Actual dense triangle self-overlap and independent eye / lip aperture
check on source and each resulting surface. Original base intersections
are not silently removed or described as a clean model."""
import bpy,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-004';data=np.load(D/'dense-source-geometry-local.npz');P=data['vertices'];T=data['triangles']
bpy.ops.wm.open_mainfile(filepath=str(D/'V279-dense-source-work.blend'))
s=bpy.data.scenes['A05 | V279 dense source surface'];bpy.context.window.scene=s;bpy.context.view_layer.update()
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==len(P))
actual=np.array([v.co[:]for v in h.data.vertices])*1000;assert np.max(abs(actual-P))<1e-8
h.data.calc_loop_triangles();assert np.array_equal(np.array([t.vertices[:]for t in h.data.loop_triangles]),T)
eyes=[];eb=[]
for o in s.objects:
 if o.type=='MESH'and len(o.data.vertices)==546:
  pts=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices])*1000;cen=(pts.min(0)+pts.max(0))/2
  o.data.calc_loop_triangles();eyet=[tuple(t.vertices)for t in o.data.loop_triangles]
  eb.append(BVHTree.FromPolygons([Vector(v)for v in pts],eyet,all_triangles=True,epsilon=0));eyes.append((cen,pts))
tri=T.tolist()
def tree(p):return BVHTree.FromPolygons([Vector(v)for v in p],tri,all_triangles=True,epsilon=0)
def overlap(t):
 raw=t.overlap(t);pairs=set()
 for i,j in raw:
  if i<j:
   a,b=tri[i],tri[j]
   if not (a[0]in b or a[1]in b or a[2]in b):pairs.add((i,j))
 del raw;gc.collect()
 return pairs
ex,ez=data['eye_x'],data['eye_z'];mx,mz=data['mouth_x'],data['mouth_z']
def scan(b,v,scale=1):
 apert=np.zeros((len(ez),len(ex)),bool)
 for i,z in enumerate(ez):
  for j,x in enumerate(ex):
   o=Vector((x,-120,z));di=Vector((0,1,0));head,_,_,hd=b.ray_cast(o,di,200)
   ed=min([r[3]for r in [q.ray_cast(o,di,200)for q in eb]if r[0]is not None]or[1000])
   apert[i,j]=(ed<1000 and (head is None or ed<hd))
 slit=np.zeros((len(mz),len(mx)),bool)
 for i,z in enumerate(mz):
  for j,x in enumerate(mx):
   hit,_,_,_=b.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200);slit[i,j]=(hit is None or hit.y>0)
 g=slit.sum(0)*.15
 a={'mouth_slit_area_mm2':float(slit.sum()*.03),'mid_gap_median_mm':float(np.median(g[abs(mx)<=12])),'max_gap_mm':float(g.max()),'eye_areas':[]}
 for cen,pts in eyes:
  sel=abs(ex-cen[0])<17;iz,ix=np.nonzero(apert[:,sel]);xx=ex[sel][ix];zz=ez[iz]
  r0=np.linalg.norm(P-cen,axis=1);r1=np.linalg.norm(v-cen,axis=1);rad=(pts.max(0)-pts.min(0)).max()/2
  shell=(r0>rad-.9)&(r0<rad+.5)&(P[:,1]<cen[1]+.5)
  dr=r1[shell]-r0[shell]
  a['eye_areas'].append({'side':'L'if cen[0]>0 else 'R','aperture_visible_mm2':float(len(xx)*.04),'aperture_width_mm':float(xx.max()-xx.min()+.2),'aperture_height_mm':float(zz.max()-zz.min()+.2),'contact_shell_count':int(shell.sum()),'max_abs_radial_source_delta_mm':float(abs(dr).max())if len(dr)else None})
 return a
print('build source BVH',len(P),len(T),flush=True)
t=tree(P);base=overlap(t);base_scan=scan(t,P);print('baseline overlap',len(base),base_scan,flush=True);del t;gc.collect()
report={'source_evaluated_triangle_count':len(T),'source_nonadjacent_pairs':len(base),'source_scan':base_scan,'trials':[]}
for name in ['subtle','defined','strong','defined_neutral_seam','defined_reference_curve','soft_anatomy','soft_neutral_seam','soft_reference_curve','soft_balanced']:
 v=np.load(D/(name+'-dense-sculpt.npz'))['vertices'].astype(np.float64)*1000
 b=tree(v);pairs=overlap(b);new=pairs-base;removed=base-pairs;reg={}
 for i,j in new:
  x,y,z=v[T[[i,j]]].reshape(-1,3).mean(0)
  k='deep_orbit'if abs(x)>10 and y>5 and abs(z)<25 else('mouth'if abs(x)<30 and -90<z<-50 else('eyelid'if abs(x)>12 and -10<z<19 else'other'));reg[k]=reg.get(k,0)+1
 row={'name':name,'nonadjacent_overlap_pairs':len(pairs),'new_pairs':len(new),'removed_pairs':len(removed),'new_regions':reg,'scan':scan(b,v)}
 report['trials'].append(row);print(json.dumps(row),flush=True)
 del b;gc.collect()
json.dump(report,open(D/'dense-overlap-and-aperture-audit.json','w'),indent=2)
