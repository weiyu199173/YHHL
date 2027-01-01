"""V278: independently sculpt actual A01 mouth and orbital structures.
All coordinates below are in V277 mesh's measured mm coordinate frame, not
private reference pixels. Geometry-only, no old face/morph/texture. Compare
different strengths with true evaluated head/eye intersections and slit
ray tests. Never declare a cosmetic result from a metric alone."""
import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-003'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
h=next(o for o in s.objects if 'fitted female head'in o.name)
p=np.array([v.co[:]for v in h.data.vertices])*1000
h.data.calc_loop_triangles();T=np.array([t.vertices[:]for t in h.data.loop_triangles]);E=np.array([e.vertices[:]for e in h.data.edges])
d=np.load(D/'actual-anatomy-numeric.npz');xs=d['mouth_x'];zs=d['mouth_z'];depth=d['mouth_depth']
# Source slit centre and full vertical gap determined by ray samples per X.
cent=[];width=[]
for j,x in enumerate(xs):
 q=zs[depth[:,j]>0]
 cent.append(float((q.min()+q.max())/2)if len(q)else -71.7)
 width.append(float(q.max()-q.min()+.2)if len(q)else 0.)
cent=np.array(cent);width=np.array(width)
# smooth measured centre gently to handle finite scan sampling.
from mathutils import Vector
for _ in range(2):cent=np.convolve(np.pad(cent,2,mode='edge'),[.1,.2,.4,.2,.1],mode='valid')
eyes=json.load(open(D/'anatomy-probe.json'))['eyes']
def smooth(a,b,t):
 q=np.clip((t-a)/(b-a),0,1);return q*q*(3-2*q)
def gauss(a,s):return np.exp(-.5*(a/s)**2)
def sculpt(config):
 v=p.copy();x,y,z=p.T;g=np.interp(x,xs,cent);gap=np.interp(x,xs,width);dz=z-g
 # Real lip separation reduction, upper and lower exchange smoothly across
 # the measured seam. No forced contact or topology collapse.
 local=(1-smooth(18.,25.,abs(x)))*(1-smooth(6.,12.,abs(dz)))*(1-smooth(-19.,-8.,y))
 # maximum amplitude limited to partly closing measured source aperture.
 A=config['closure']*np.minimum(1.,gap/2.)
 v[:,2]-=A*np.tanh(dz/config.get('closure_width',1.12))*gauss(dz,5.0)*local
 # Upper lip Cupid-bow peaks and lower lip body. Signed displacement is
 # primarily anterior, shallow and smooth; source lip topology remains.
 front=(1-smooth(-22,-12,y))
 upper=gauss(dz-4.8,3.2)*(1-smooth(15,23,abs(x)))*front
 lower=gauss(dz+5.8,3.7)*(1-smooth(15,24,abs(x)))*front
 cupid=(.55+.45*gauss(abs(x)-5.5,3.5))
 v[:,1]-=config['upper_volume']*upper*cupid + config['lower_volume']*lower
 v[:,2]+=config['cupid_peak']*upper*gauss(abs(x)-5.5,3.5)
 v[:,2]-=.30*config['cupid_peak']*lower*gauss(x,8)
 # Subtle malar plane, never narrow the already calibrated jaw silhouette.
 cheek=gauss(abs(x)-39,9)*gauss(z+29,13)*(1-smooth(0,17,y))
 v[:,1]-=config['cheek']*cheek
 # Nasal profile: softly support root and soften tip rather than lengthening
 # or squeezing entire nose. Independent profile trial.
 root=gauss(x,8.5)*gauss(z-1,10)*(1-smooth(-16,-7,y))
 tip=gauss(x,6.5)*gauss(z+31,5)*(1-smooth(-33,-20,y))
 v[:,1]-=config['nose_root']*root;v[:,1]+=config['nose_tip']*tip
 v[:,2]+=.35*config['nose_tip']*tip
 # Actual lid surface angular sculpt. Use source orbital radius and
 # constrain eyelid to lie at its pre-sculpt radial distance to real eye.
 for eye in eyes:
  c=np.array(eye['center_mm']);o=p-c;r=np.linalg.norm(o,axis=1);ox,oy,oz=o.T
  sign=np.sign(c[0])
  # relaxed almond aperture (outer canthus up, inner slightly down);
  # independent pose of each eye with no eyeball transformation.
  theta=sign*np.deg2rad(config['canthus_tilt_deg'])
  xr=ox*np.cos(theta)-oz*np.sin(theta)
  zr=ox*np.sin(theta)+oz*np.cos(theta)
  # positive oz is upper lid; narrowing in the upper lid rather than
  # simply scaling eye geometry. Taper at far corners and brow.
  upper_a=config['upper_lid']*smooth(.5,3.5,oz)*gauss(oz-5.0,5.5)*gauss(ox,11.)
  lower_a=config['lower_lid']*smooth(.2,3.,-oz)*gauss(oz+4.5,5.5)*gauss(ox,12.)
  zr=zr-upper_a+lower_a
  des=np.c_[xr,oy,zr]
  # keep actual contact with eye in radial coordinates
  des=des*(r/np.maximum(np.linalg.norm(des,axis=1),1e-9))[:,None]
  w=(1-smooth(13.3,21.5,r))*(1-smooth(1.,5.,oy))*(1-smooth(13.,19.,abs(oz)))
  # Add only angular deformation, keep deep socket protected from V277.
  v+=((des-o)*w[:,None])
 return v
def evaluated(v):
 for q,x in zip(h.data.vertices,v/1000):q.co=x
 h.data.update();bpy.context.view_layer.update()
 ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 pts=np.array([q.co[:]for q in m.vertices])*1000;tri=np.array([t.vertices[:]for t in m.loop_triangles]);ev.to_mesh_clear()
 b=BVHTree.FromPolygons([Vector(q)for q in pts],tri.tolist(),all_triangles=True,epsilon=0)
 return pts,tri,b
def pairset(tree,tri):
 return {(i,j)for i,j in tree.overlap(tree)if i<j and not set(tri[i]).intersection(tri[j])}
def geometry(v):
 def normal(q):return np.cross(q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]])
 a=normal(p);b=normal(v);aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1)
 dot=np.sum(a*b,axis=1)/np.maximum(aa*bb,1e-12)
 edge=np.linalg.norm(v[E[:,1]]-v[E[:,0]],axis=1)/np.maximum(np.linalg.norm(p[E[:,1]]-p[E[:,0]],axis=1),1e-12)
 return {'normal_dot_min':float(dot.min()),'negative_or_zero_normal_dot':int((dot<=0).sum()),'degenerate_triangles':int((bb<1e-8).sum()),'edge_stretch_ratio_percentiles':{str(k):float(np.percentile(edge,k))for k in [0,1,5,50,95,99,100]},'max_displacement_mm':float(np.linalg.norm(v-p,axis=1).max())}
eye_trees=[]
for o in s.objects:
 if o.type=='MESH'and 'eye.'in o.name:
  po=[o.matrix_world@vv.co*1000 for vv in o.data.vertices];o.data.calc_loop_triangles();tt=[tuple(t.vertices)for t in o.data.loop_triangles]
  eye_trees.append(BVHTree.FromPolygons(po,tt,all_triangles=True,epsilon=0))
# fixed independent orthographic scans, compare baseline and candidates
mx=np.arange(-23,23.01,.5);mz=np.arange(-75,-65,.1);ex=np.arange(-49,49.01,.25);ez=np.arange(-13,16.01,.25)
def scan(b):
 slit=np.zeros((len(mz),len(mx)),bool)
 for i,z in enumerate(mz):
  for j,x in enumerate(mx):
   hit,_,_,_=b.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200)
   slit[i,j]=hit is None or hit.y>0
 apert=np.zeros((len(ez),len(ex)),bool)
 for i,z in enumerate(ez):
  for j,x in enumerate(ex):
   o=Vector((x,-120,z));di=Vector((0,1,0));ht,_,_,hd=b.ray_cast(o,di,200)
   ed=min([r[3]for r in [q.ray_cast(o,di,200)for q in eye_trees]if r[0]is not None]or[1000])
   apert[i,j]=ed<1000 and(ht is None or ed<hd)
 central=abs(mx)<=12;g=slit.sum(axis=0)*.1
 out={'mouth_open_slit_area_mm2':float(slit.sum()*.05),'mouth_middle_median_gap_mm':float(np.median(g[central])),'mouth_max_gap_mm':float(g.max()),'eye_visibility':[]}
 for e in eyes:
  c=e['center_mm'];sel=abs(ex-c[0])<16;iz,ix=np.nonzero(apert[:,sel]);xx=ex[sel][ix];zz=ez[iz]
  if len(xx):
   w=xx.max()-xx.min()+.25;he=zz.max()-zz.min()+.25
   out['eye_visibility'].append({'name':e['name'],'visible_area_mm2':len(xx)*.25**2,'width_mm':float(w),'height_mm':float(he),'height_width_ratio':float(he/w)})
 return out,slit,apert
P0,tri,b0=evaluated(p);base=pairset(b0,tri);base_scan,bs,be=scan(b0)
# Fixed before looking at variants, strengths measured in actual mm/deg.
configs=[
 {'name':'mild','closure':.8,'upper_volume':.42,'lower_volume':.50,'cupid_peak':.35,'canthus_tilt_deg':4.,'upper_lid':.48,'lower_lid':.16,'cheek':.45,'nose_root':.60,'nose_tip':.30},
 {'name':'defined','closure':1.05,'upper_volume':.85,'lower_volume':.82,'cupid_peak':.70,'canthus_tilt_deg':7.,'upper_lid':.80,'lower_lid':.24,'cheek':.75,'nose_root':.95,'nose_tip':.45},
 {'name':'defined_lip_only','closure':1.05,'upper_volume':.85,'lower_volume':.82,'cupid_peak':.70,'canthus_tilt_deg':3.,'upper_lid':.40,'lower_lid':.10,'cheek':.45,'nose_root':.35,'nose_tip':.15},
 {'name':'relaxed','closure':1.65,'closure_width':1.60,'upper_volume':1.20,'lower_volume':1.10,'cupid_peak':.85,'canthus_tilt_deg':8.5,'upper_lid':1.25,'lower_lid':.38,'cheek':1.00,'nose_root':1.25,'nose_tip':.55},
 {'name':'relaxed_profile_hold','closure':1.65,'closure_width':1.60,'upper_volume':1.20,'lower_volume':1.10,'cupid_peak':.85,'canthus_tilt_deg':7.0,'upper_lid':1.20,'lower_lid':.35,'cheek':.85,'nose_root':.60,'nose_tip':.00}]
report={'source':'V277 A01 female independent fitted head; source 203 nonadjacent evaluated overlap pairs','baseline':{'scan':base_scan,'evaluated_overlap_pairs':len(base)},'trials':[]}
for c in configs:
 v=sculpt(c);pts,tr,b=evaluated(v);assert np.array_equal(tr,tri)
 pair=pairset(b,tri);q,ss,ee=scan(b);geo=geometry(v)
 # report exact regional counts (not private landmarks) for new pairs.
 regions={}
 for i,j in pair-base:
  center=pts[tri[[i,j]]].reshape(-1,3).mean(0);x,y,z=center
  region='deep_orbit'if abs(x)>10 and y>5 and abs(z)<25 else ('mouth'if abs(x)<32 and z<-52 and z>-86 else('eye_surface'if abs(x)>12 and abs(z)<23 else'other'))
  regions[region]=regions.get(region,0)+1
 row={'config':c,'scan':q,'geometry':geo,'evaluated_overlap_pairs':len(pair),'new_pairs':len(pair-base),'removed_pairs':len(base-pair),'new_regions':regions}
 report['trials'].append(row);print(json.dumps(row),flush=True)
 np.savez_compressed(D/(c['name']+'-geometry.npz'),vertices=v/1000,source=p/1000,slit=ss,eye_visible=ee,mouth_x=mx,mouth_z=mz,eye_x=ex,eye_z=ez)
json.dump(report,open(D/'anatomy-variant-audit.json','w'),indent=2)
print('BASELINE',json.dumps(base_scan),len(base),flush=True)
