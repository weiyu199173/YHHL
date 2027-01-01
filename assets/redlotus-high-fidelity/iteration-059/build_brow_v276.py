"""Native V267 eyebrow edge refinement; original curve datablocks retained exactly.
No new eyebrow fibers, no replacement face, no reference texture."""
import bpy,numpy as np,json,hashlib,os,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();variant=os.getenv('RL_VARIANT','A');bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v275.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();tree=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear()
def digest(data):
 h=hashlib.sha256()
 for s in data.splines:
  h.update(s.type.encode());h.update(np.array([s.material_index,s.use_cyclic_u,len(s.points)],np.int32).tobytes())
  for p in s.points:h.update(np.asarray([*p.co,p.radius,p.tilt],np.float32).tobytes())
 return h.hexdigest()
def sd(x):
 p=Vector(x);q,n,_,d=tree.find_nearest(p);return float((p-q).dot(n))
def sm(a,b,v):t=np.clip((v-a)/(b-a),0.,1.);return t*t*(3-2*t)
P={'A':(.12,.22,.34,.26),'B':(.20,.33,.49,.39)}[variant]
output={'variant':variant,'baseline':'V275','edge_profiles':{'medial_length_reduction_max':P[0],'tail_length_reduction_max':P[1],'medial_radius_reduction_max':P[2],'tail_radius_reduction_max':P[3]},'groups':[]}
rng=np.random.default_rng(276267)
for side in ('L','R'):
 o=bpy.data.objects[f'V267 natural groomed brow {side}'];old=o.data;assert all(s.type=='POLY' and len(s.points)==7 for s in old.splines);assert old.shape_keys is None
 h=digest(old);old.use_fake_user=True;new=old.copy();new.name=f'V276 softly tapered existing brow {side}';new.use_fake_user=False;o.data=new
 inv=o.matrix_world.inverted();records=[];affected=0;fallback=0;newpenetration=0;originalnegative=0
 for i,(src,dst)in enumerate(zip(old.splines,new.splines)):
  world=np.array([o.matrix_world@Vector(p.co[:3])for p in src.points],dtype=np.float64);root=world[0];x=abs(root[0])*1000
  d0=np.r_[0,np.linalg.norm(np.diff(world,axis=0),axis=1).cumsum()];ell=d0[-1]
  if ell<1e-9:raise RuntimeError('zero native fiber')
  rad0=np.array([p.radius for p in src.points])
  inner=1-sm(17.0,28.0,x);tail=sm(47.0,61.0,x)
  amount=np.clip(inner+tail,0,1)
  # Root exact, central zone 28–47mm identical. Shorten along *actual original*
  # arc and keep old taper profile, never scale a straight chord into skin.
  noise=float(rng.uniform(-.035,.035));rf=1-P[2]*inner-P[3]*tail+noise*amount;lf=1-P[0]*inner-P[1]*tail
  if amount<=1e-10:
   records.append({'spline':i,'root_abs_x_mm':x,'original_length_mm':ell*1000,'new_length_mm':ell*1000,'radius_factor':1.,'length_fraction':1.,'changed':False});continue
  rnew=rad0*rf;s0=np.array([sd(a)for a in world]);originalnegative+=int((s0[1:]<-.00001).sum())
  for trial in (1.,.75,.5,.25,0.):
   f=1-(1-lf)*trial;ds=d0*f
   q=np.column_stack([np.interp(ds,d0,world[:,j])for j in range(3)]);q[0]=root
   s1=np.array([sd(a)for a in q])
   # Compare sampled centerline and estimated radial swept envelope. Do not
   # introduce clear->penetrating points. If needed, keep original curve path.
   oldenv=s0-rad0*old.bevel_depth;newenv=s1-rnew*new.bevel_depth
   bad=((s0[1:]>=0)&(s1[1:]<-.00001))|((oldenv[1:]>=0)&(newenv[1:]<-.00001))
   if not bad.any():break
  assert not bad.any()
  fallback+=int(trial!=1);newpenetration+=int(bad.sum())
  for j,(pt,r)in enumerate(zip(dst.points,rnew)):
   if j>0:
    p=inv@Vector(q[j]);pt.co=(*p,src.points[j].co[3])
   pt.radius=float(r)
  assert np.array_equal(np.array(dst.points[0].co),np.array(src.points[0].co)) and dst.material_index==src.material_index
  L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
  affected+=1
  records.append({'spline':i,'root_abs_x_mm':x,'original_length_mm':ell*1000,'new_length_mm':float(L*1000),'radius_factor':float(rf),'length_fraction':float(f),'centerline_trial':float(trial),'original_nonroot_min_signed_mm':float(s0[1:].min()*1000),'new_nonroot_min_signed_mm':float(s1[1:].min()*1000),'changed':True})
 assert digest(old)==h and len(old.splines)==len(new.splines)
 output['groups'].append({'object':o.name,'original_data':old.name,'new_data':new.name,'original_data_sha256':h,'new_data_sha256':digest(new),'source_original_data_preserved':old.use_fake_user,'actual_fibers':len(new.splines),'actual_control_points':sum(len(s.points)for s in new.splines),'affected_fibers':affected,'fallback_length_adjustment_fibers':fallback,'new_centerline_or_envelope_penetrations':newpenetration,'original_negative_nonroot_centerline_points':originalnegative,'records':records})
(R/'brow-build-v276.json').write_text(json.dumps(output,indent=2));print([(g['object'],g['actual_fibers'],g['affected_fibers'],g['fallback_length_adjustment_fibers'])for g in output['groups']])
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v276.blend'),compress=True)
