"""Reshape actual swept lock meshes using their existing ordered 16-vertex rings.
Paired physical filaments share ring-local frames, with lower deformation weight
to retain the natural outer volume. Preserve roots and other objects."""
import bpy,numpy as np,json,math,re
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v262.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
dg=bpy.context.evaluated_depsgraph_get();body=bpy.data.objects['Continuous organic body and flexible suit'];ev=body.evaluated_get(dg);me=ev.to_mesh()
bv=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3.-2.*t)
def signed(p):
 h,n,_,_=bv.find_nearest(Vector(p));return (Vector(p)-h).dot(n) if h is not None else 1.
def worldmat(o):return np.array(o.matrix_world,dtype=np.float64)
def worldcoords(o,pts):
 m=worldmat(o);return pts@m[:3,:3].T+m[:3,3]
def localcoords(o,pts):
 m=np.array(o.matrix_world.inverted(),dtype=np.float64);return pts@m[:3,:3].T+m[:3,3]
rays=json.load(open('tail-rays-v262.json'))['counts']
targets=[]
for o in hair.all_objects:
 if o.type!='MESH': continue
 if re.fullmatch(r'V165 independent rear flowing supported burgundy lock [1-5]',o.name) or re.fullmatch(r'V25 high gathered individually tapering wavy lock (02|03|09|10|11) coherent c',o.name):
  targets.append(o)
assert len(targets)==10,len(targets)
reports=[];section_reports=[];clearance=[]
for o in sorted(targets,key=lambda x:x.name):
 v=o.data.vertices;n=len(v);assert n%16==0 and list(o.data.polygons[0].vertices)==[0,1,17,16] and not o.data.shape_keys
 N=n//16;coords=np.array([tuple(q.co) for q in v]);P=worldcoords(o,coords).reshape(N,16,3);C=P.mean(axis=1)
 # Continuously sampled local frame from source rings. SVD principal axes encode
 # the actual varying elliptic cross section, with no assumed world-axis radius.
 D=P-C[:,None,:];_,S,B=np.linalg.svd(D,full_matrices=False)
 # Keep anchor/root and distal tip, do most of the thickness reduction in the
 # middle of the sweep. Protect nape where coverage was recently restored.
 t=np.linspace(0,1,N);g=np.array([smooth(.12,.25,k)*(1-smooth(.89,1.,k)) for k in t])
 g*=np.array([smooth(.066,.112,c[1])*(1-smooth(.214,.249,c[2])) for c in C])
 nape=np.exp(-((C[:,2]-.111)/.044)**2)*np.clip((np.abs(C[:,0])-.025)/.03,0,1)
 g*=1-.70*nape
 v165=o.name.startswith('V165');w=(.39 if v165 else .25);h=(.43 if v165 else .32)
 # Use direct per-ring projection on its true two principal axes. No sign dependence.
 modes=np.ones((N,3));modes[:,0]-=w*g;modes[:,1]-=h*g
 # Deterministic multiscale local section relief, small relative to lock radius;
 # true 3D longitudinal ridges disrupt a featureless elliptical highlight.
 theta=np.arange(16)*2*np.pi/16
 rmod=1+(g[:,None]*(.060*np.cos(5*theta[None,:]+3.3*t[:,None])+.028*np.sin(3*theta[None,:]-5*t[:,None])))
 coeff=np.einsum('nki,nji->nkj',D,B)
 M=np.einsum('nkj,nji->nki',coeff*modes[:,None,:],B)*rmod[:,:,None]
 # Cross-section centroids remain at original centerlines.
 M-=M.mean(axis=1)[:,None,:];Q=C[:,None,:]+M
 delta=np.linalg.norm(Q-P,axis=2)
 for j,(a,b) in enumerate(zip(P.reshape(-1,3),Q.reshape(-1,3))):
  if np.linalg.norm(a-b)>1e-8:clearance.append((signed(a),signed(b)))
 o.data.vertices.foreach_set('co',localcoords(o,Q.reshape(-1,3)).astype(np.float32).ravel());o.data.update()
 reports.append({'object':o.name,'type':'MESH','changed_native_coordinates':int((delta>1e-7).sum()),'max_displacement_mm':float(delta.max()*1000)})
 section_reports.append({'object':o.name,'source_rings':N,'points_per_ring':16,'source_width_mm_max':float(2*np.max(np.abs(coeff[:,:,0]))*1000),'source_depth_mm_max':float(2*np.max(np.abs(coeff[:,:,1]))*1000),'median_major_scale_interior':float(np.median(modes[g>.5,0])) if (g>.5).any() else None,'median_minor_scale_interior':float(np.median(modes[g>.5,1])) if (g>.5).any() else None,'actual_centroid_drift_mm':float(np.linalg.norm(Q.mean(1)-C,axis=1).max()*1000),'geometry_profile':'actual SVD ring axes / common ring-local transform'})
 # The author built paired curves using the same number of ordered ring samples.
 # Transform each point with the matching ring, using a weaker cross-section 
 # narrowing than the core, so the independently editable keratin strands span 
 # the outline. The core moves inward beneath the fibers rather than swallowing them.
 prefix=o.name.replace(' coherent c','')
 curves=[c for c in hair.all_objects if c.type=='CURVE' and (c.name.startswith(prefix+' genuine' if v165 else prefix+' real filam') or (not v165 and c.name==f'V25 loose long individual strand wave {prefix[-2:]}'))]
 assert len(curves)==(1 if v165 else 2),(o.name,[c.name for c in curves])
 for c in curves:
  nchange=0;maxd=0.;maxcenter=0.
  for s in c.data.splines:
   assert s.type!='BEZIER' and len(s.points)==N,(c.name,len(s.points),N)
   p=np.array([tuple(x.co[:3]) for x in s.points],float);pw=worldcoords(c,p)
   rel=pw-C;cr=np.einsum('ni,nji->nj',rel,B)
   # about 40% of the core narrowing; fibers retain their independent contour.
   fac=1-(1-modes)*.40
   nq=C+np.einsum('nj,nji->ni',cr*fac,B)
   change=np.linalg.norm(nq-pw,axis=1);nchange+=int((change>1e-7).sum());maxd=max(maxd,float(change.max()*1000))
   for point,k in zip(s.points,localcoords(c,nq)):
    point.co=(*k,point.co[3])
  c.data.update_tag();reports.append({'object':c.name,'type':'CURVE','changed_native_coordinates':nchange,'max_displacement_mm':maxd})
a,b=np.array(clearance).T
new=(a>.001)&(b<-.0005)
assert int(new.sum())==0,int(new.sum())
counts={n:v for n,v in rays.items() if n in {r['object'] for r in reports}}
res={'baseline':'V262','candidate':'V263','actual_baseline_target_ray_hits':sum(counts.values()),'actual_baseline_target_ray_counts':counts,'actual_changed_objects':reports,'actual_changed_coordinate_entries':sum(r['changed_native_coordinates']for r in reports),'native_meshes_changed':10,'native_curve_groups_changed':15,'max_actual_displacement_mm':max(r['max_displacement_mm']for r in reports),'section_reports':section_reports,'mesh_vertices_actual_body_tested':len(a),'new_body_penetrations_gt_0_5mm_from_previously_clear':int(new.sum()),'body_signed_clearance_mm_before_percentiles':(np.percentile(a,[0,5,50,95,100])*1000).tolist(),'body_signed_clearance_mm_after_percentiles':(np.percentile(b,[0,5,50,95,100])*1000).tolist(),'scope':'local native swept ring cross section and existing paired physical fibers; static neutral body clearance but no rig collision approval'}
(R/'lock-section-study-v263.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items()if k not in ('section_reports','actual_changed_objects','actual_baseline_target_ray_counts')},indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v263.blend'),compress=True)
