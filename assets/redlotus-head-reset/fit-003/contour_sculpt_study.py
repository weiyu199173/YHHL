"""Alternate visible facial architecture candidate: constrained bilateral
mandibular contour and full lip boundaries on V278 anatomy study, while
preserving the independent CC0 source, skull, neck and inner sockets.
Coordinates expressed only in actual V277 mesh millimetres. Never stores
private reference pixels. Tests control vs two predetermined strengths."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'fitted female head'in o.name)
p=np.array([v.co[:]for v in h.data.vertices])*1000
h.data.calc_loop_triangles();T=np.array([t.vertices[:]for t in h.data.loop_triangles]);E=np.array([e.vertices[:]for e in h.data.edges])
d=np.load(D/'actual-anatomy-numeric.npz');xs=d['mouth_x'];zs=d['mouth_z'];depth=d['mouth_depth'];mcenter=[]
for j in range(len(xs)):
 b=zs[depth[:,j]>0];mcenter.append((b.max()+b.min())/2 if len(b)else -71.7)
mcenter=np.asarray(mcenter)
for _ in range(2):mcenter=np.convolve(np.pad(mcenter,2,mode='edge'),[.1,.2,.4,.2,.1],mode='valid')
def sm(a,b,t):
 i=np.clip((t-a)/(b-a),0,1);return i*i*(3-2*i)
def g(t,s):return np.exp(-.5*(t/s)**2)
def sculpt(q,c):
 # Bilateral (no fabricated asymmetry from a perspective concept image).
 v=q.copy();x,y,z=q.T;ax=abs(x)
 lat=sm(18,34,ax);front_gate=sm(-24,-9,y);neck=sm(-135,-116,z)
 # Smooth mandibular plane from cheek to chin; no changes to sagittal
 # chin contour or neck attachment. Strongest deformation at mid-jaw.
 width=(c['mid_jaw']*g(z+76,12)+c['lower_jaw']*g(z+102,11))*lat*front_gate*neck
 v[:,0]-=x*width
 v[:,2]+=(-c['jaw_drop']*g(z+76,11)+c['chin_lift']*g(z+101,10))*lat*front_gate*neck
 # Full vermillion surface, raise upper boundary and lower the lower boundary;
 # do not move seam to cover the original hole. Same topology.
 center=np.interp(x,xs,mcenter);dz=z-center
 # Explicit zero support within .9 mm of seam, preserving closure anatomy.
 edge=sm(.9,2.9,abs(dz))
 ant=(1-sm(-24,-13,y))*edge
 upper=g(dz-5.4,2.9)*g(x,14)*ant*(.88+.12*g(ax-5.5,3))
 lower=g(dz+6.0,3.4)*g(x,13)*ant
 v[:,2]+=c['upper_height']*upper-c['lower_height']*lower
 # mild fine alar lower contour lowering: source nasal tip already fitted;
 # only lateral alar base, avoid distal tip or septum.
 alar=g(ax-12.5,5.0)*g(z+40,6.)*(1-sm(-26,-17,y))
 v[:,2]-=c['alar_drop']*alar
 return v
def evaluate(v):
 for vv,r in zip(h.data.vertices,v/1000):vv.co=r
 h.data.update();bpy.context.view_layer.update();obj=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=obj.to_mesh();m.calc_loop_triangles();pts=np.array([vv.co[:]for vv in m.vertices])*1000;tri=np.array([t.vertices[:]for t in m.loop_triangles]);obj.to_mesh_clear()
 tree=BVHTree.FromPolygons([Vector(r)for r in pts],tri.tolist(),all_triangles=True,epsilon=0)
 pairs={(i,j)for i,j in tree.overlap(tree)if i<j and not set(tri[i]).intersection(tri[j])}
 return pairs,pts,tri,tree
base,_,T2,_=evaluate(p)
configs=[
 {'name':'contour_balanced','source':'almond_uniform_1055','mid_jaw':.055,'lower_jaw':.047,'jaw_drop':2.1,'chin_lift':.85,'upper_height':1.05,'lower_height':1.35,'alar_drop':.55},
 {'name':'contour_reference','source':'almond_uniform_1055','mid_jaw':.092,'lower_jaw':.073,'jaw_drop':3.4,'chin_lift':1.3,'upper_height':1.75,'lower_height':1.9,'alar_drop':.85},
 {'name':'contour_reference_large_eye','source':'almond_uniform_1075','mid_jaw':.092,'lower_jaw':.073,'jaw_drop':3.4,'chin_lift':1.3,'upper_height':1.75,'lower_height':1.9,'alar_drop':.85},
 {'name':'contour_hybrid_large_eye','source':'almond_uniform_1075','mid_jaw':.092,'lower_jaw':.073,'jaw_drop':3.4,'chin_lift':1.3,'upper_height':1.25,'lower_height':1.45,'alar_drop':.75}]
out={'source':'V277 A01 source and V278 relaxed geometry; uniform orbital scale alternative; no rejected prior face','baseline_overlap_pairs':len(base),'trials':[]}
def metrics(v):
 a=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);b=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])
 aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);dot=(a*b).sum(1)/np.maximum(aa*bb,1e-12);e=np.linalg.norm(v[E[:,1]]-v[E[:,0]],axis=1)/np.maximum(np.linalg.norm(p[E[:,1]]-p[E[:,0]],axis=1),1e-12)
 return {'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles':int((bb<1e-8).sum()),'edge_stretch_ratio_percentiles':{str(k):float(np.percentile(e,k))for k in [0,1,5,50,95,99,100]},'max_displacement_mm':float(np.linalg.norm(v-p,axis=1).max()),'max_neck_below_neg135mm_displacement_mm':float(np.linalg.norm((v-p)[p[:,2]<-135],axis=1).max())}
def scan(tree):
 mx=np.arange(-23,23.01,.5);mz=np.arange(-75,-65,.1);slit=np.zeros((len(mz),len(mx)),bool)
 for i,z in enumerate(mz):
  for j,x in enumerate(mx):
   hit,_,_,_=tree.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200);slit[i,j]=hit is None or hit.y>0
 gap=slit.sum(axis=0)*.1
 return {'mouth_open_slit_area_mm2':float(slit.sum()*.05),'mouth_middle_median_gap_mm':float(np.median(gap[abs(mx)<=12])),'mouth_max_gap_mm':float(gap.max())}
for c in configs:
 a=np.load(D/(c['source']+'-geometry.npz'));q=a['vertices']*1000;v=sculpt(q,c);scale=float(a['eye_scale'])
 pairs,pts,tr,tree=evaluate(v);assert np.array_equal(tr,T2);regions={}
 for i,j in pairs-base:
  x,y,z=pts[tr[[i,j]]].reshape(-1,3).mean(0)
  k='deep_orbit'if abs(x)>10 and y>5 and abs(z)<25 else('mouth'if abs(x)<35 and -88<z<-50 else'other')
  regions[k]=regions.get(k,0)+1
 row={'config':c,'uniform_eye_scale':scale,'geometry':metrics(v),'evaluated_overlap_pairs':len(pairs),'new_pairs':len(pairs-base),'removed_pairs':len(base-pairs),'new_regions':regions,'mouth_scan':scan(tree)}
 out['trials'].append(row);print(json.dumps(row),flush=True)
 np.savez_compressed(D/(c['name']+'-geometry.npz'),vertices=v/1000,source=p/1000,eye_scale=scale)
json.dump(out,open(D/'contour-sculpt-audit.json','w'),indent=2)
