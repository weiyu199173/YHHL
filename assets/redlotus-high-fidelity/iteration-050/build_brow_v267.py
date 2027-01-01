"""Re-groom all original 2789 existing eyebrow filaments with natural thick
inner/mid body and tapered tail, reproject every point to the actual evaluated
native skin. Preserve original V250 curves and isolated materials in archive."""
import bpy,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v266.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();e=body.evaluated_get(dg);m=e.to_mesh()
bv=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:]for p in m.polygons],all_triangles=False);e.to_mesh_clear()
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def sm(a,b,u):
 t=max(0.,min(1.,(u-a)/(b-a)));return t*t*(3-2*t)
def signed(p):
 h,n,_,_=bv.find_nearest(Vector(p));return (Vector(p)-h).dot(n) if h is not None else 1.
report={}
for side in ('L','R'):
 old=bpy.data.objects['V250 balanced surface-rooted brow '+side];orig=old.data
 cols=list(old.users_collection);new=orig.copy();new.name='V267 natural groomed brow '+side;new.bevel_depth=.000046
 old_mats=[m for m in new.materials]
 for i,mat in enumerate(old_mats):
  cp=mat.copy();cp.name=f'V267 {side} deep neutral brow keratin {i}';p=next(n for n in cp.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  oldc=list(p.inputs['Base Color'].default_value);p.inputs['Base Color'].default_value=(*[oldc[k]*[.76,.86,.88][k]for k in range(3)],oldc[3])
  new.materials[i]=cp
 src=[np.array([list(old.matrix_world@Vector(p.co[:3]))for p in s.points],dtype=float)for s in orig.splines];roots=np.array([s[0]for s in src]);ax=np.abs(roots[:,0])
 t=(ax-.018)/.044;coef=np.polyfit(t,roots[:,2],3)
 inv=old.matrix_world.inverted();outpaths=[];root_dist=[];all_dist=[];failed=0;rootsnew=[];root_diffs=[];max_delta=0.
 for k,(s,ns) in enumerate(zip(src,new.splines)):
  r=s[0];sign=1. if r[0]>=0 else -1.;u=max(0,min(1,(abs(r[0])-.018)/.044));cent=float(np.polyval(coef,(abs(r[0])-.018)/.044))
  spread=1.12+.39*math.exp(-((u-.36)/.44)**2)-.38*sm(.72,1.,u)
  dzcent=-.0012*(1-u)**3+.00040*math.exp(-((u-.55)/.27)**2)-.00042*u**4
  rx=sign*(abs(r[0])-.0010*math.exp(-(u/.24)**2))
  rz=cent+(r[2]-cent)*spread+dzcent
  # Smooth safe lower edge at the natural brow ridge, away from actual lashes.
  if rz<.172:rz=.172-(.172-rz)*.40
  # The high magnification draft exposed overlong upper-edge tips. Grade 
  # the existing root-height-dependent length so upper edge is neat and
  # lower follicles maintain overlap into the natural fuller brow.
  edge_trim=sm(.45,.95,(r[2]-cent)/.002)
  ps=[];h_ok=True
  for i,p in enumerate(s):
   t=i/(len(s)-1);newx=rx+(p[0]-r[0])*(1.30+.075*(1-u))*(1-.18*edge_trim)
   newz=rz+(p[2]-r[2])*(1.24+.15*(1-u))*(1-.34*edge_trim)+.00045*(1-u)**2*math.sin(math.pi*t)
   if newz<.1705 or abs(newx)>.068: h_ok=False;break
   hit=bv.ray_cast(Vector((newx,-.3,newz)),Vector((0,1,0)),.5)[0]
   if hit is None or hit.y>=-.07:h_ok=False;break
   lift=.000064+.000185*math.sin(math.pi*t)+.000100*t
   ps.append(np.array([newx,hit.y-lift,newz]))
  if not h_ok or len(ps)!=len(s):
   failed+=1;ps=list(s)
  q=np.array(ps);outpaths.append(q);rootsnew.append(q[0]);root_diffs.append(np.linalg.norm(q[0]-s[0]));max_delta=max(max_delta,float(np.linalg.norm(q-s,axis=1).max()))
  root_dist.append(signed(q[0]));all_dist.extend(signed(v)for v in q)
  for j,(p,point) in enumerate(zip(q,ns.points)):
   local=inv@Vector(p);point.co=(*local,1.);t=j/(len(q)-1)
   point.radius=max(.055,float(point.radius)*(1-.07*sm(.7,1,t)))
 assert failed==0,failed
 assert len(new.splines)==len(orig.splines)
 ob=bpy.data.objects.new(new.name,new);ob.matrix_world=old.matrix_world
 for col in cols:col.objects.link(ob)
 for col in cols:col.objects.unlink(old)
 arch.objects.link(old);old.hide_render=old.hide_viewport=True
 rr=np.array(rootsnew);all_old=np.concatenate(src);all_new=np.concatenate(outpaths)
 lengths=lambda l:np.array([np.linalg.norm(np.diff(p,axis=0),axis=1).sum()for p in l])
 bins=[]
 for xx in np.arange(.018,.063,.005):
  oldq=(np.abs(roots[:,0])>=xx)&(np.abs(roots[:,0])<xx+.005)
  newq=(np.abs(rr[:,0])>=xx)&(np.abs(rr[:,0])<xx+.005)
  if oldq.sum() and newq.sum():
   b0=np.percentile(roots[oldq,2],[10,90]);b1=np.percentile(rr[newq,2],[10,90]);bins.append({'x_mm_mid':float((xx+.0025)*1000),'old_root_z_10_90_span_mm':float(np.ptp(b0)*1000),'new_root_z_10_90_span_mm':float(np.ptp(b1)*1000),'old_count':int(oldq.sum()),'new_count':int(newq.sum())})
 report[side]={'old_object':old.name,'new_object':ob.name,'actual_native_splines_before':len(src),'actual_native_splines_after':len(outpaths),'actual_native_point_count':sum(len(p)for p in src),'original_archived_and_hidden':True,'actual_failed_reprojection':failed,'old_root_box_mm':(np.stack([roots.min(0),roots.max(0)])*1000).tolist(),'new_root_box_mm':(np.stack([rr.min(0),rr.max(0)])*1000).tolist(),'old_length_mm_pctl':(np.percentile(lengths(src),[0,5,50,95,100])*1000).tolist(),'new_length_mm_pctl':(np.percentile(lengths(outpaths),[0,5,50,95,100])*1000).tolist(),'old_shaft_diameter_microns':orig.bevel_depth*2e6,'new_shaft_diameter_microns':new.bevel_depth*2e6,'actual_root_signed_distance_mm_pctl':(np.percentile(root_dist,[0,5,50,95,100])*1000).tolist(),'actual_all_centerline_signed_distance_mm_pctl':(np.percentile(all_dist,[0,5,50,95,100])*1000).tolist(),'actual_negative_centerline_count':int((np.array(all_dist)<0).sum()),'actual_max_root_displacement_mm':max(root_diffs)*1000,'actual_max_coordinate_displacement_mm':max_delta*1000,'width_bins':bins,'original_materials_unchanged':True,'new_material_names':[mat.name for mat in new.materials]}
 assert min(root_dist)>0 and min(all_dist)>0 and max(all_dist)<.0005,report[side]
out={'baseline':'V266','candidate':'V267','actual_brow_groups':report,'actual_original_fibers_retained':sum(r['actual_native_splines_before']for r in report.values()),'actual_candidate_fibers':sum(r['actual_native_splines_after']for r in report.values()),'no_added_fibers':True,'actual_reprojected_native_points':sum(r['actual_native_point_count']for r in report.values()),'scope':'existing native brow roots, strands and thickness; physical skin reprojection; original archived; neutral static placement only'}
(R/'brow-groom-study-v267.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items()if k!='actual_brow_groups'},flush=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v267.blend'),compress=True)
