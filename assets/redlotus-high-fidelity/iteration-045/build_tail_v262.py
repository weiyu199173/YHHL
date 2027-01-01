"""Reform the existing independently editable ponytail locks and strands
with a shared smooth world-space map, keeping the crown/root anchored."""
import bpy,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v261.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
dg=bpy.context.evaluated_depsgraph_get()
prefixes=('V17 separately sculpted long wavy ponytail lock','V25 high gathered individually tapering wavy lock','V25 loose long individual strand wave','V19 extra individual hair strands','V39 independent rear wave fibers family','V113 natural separate rear red-brown fiber family','V113 physical rear burgundy flowing sculpted ridge','V165 independent rear flowing supported burgundy lock','V194 actual continuous gathered crown-tail lock','L natural shorter nape wave','R natural shorter nape wave')
objs=[o for o in hair.all_objects if o.name.startswith(prefixes)]
assert len(objs)>70
body=bpy.data.objects['Continuous organic body and flexible suit']
ev=body.evaluated_get(dg);me=ev.to_mesh()
bv=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]);ev.to_mesh_clear()
def sm(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3.-2.*t)
def warp(p):
 x,y,z=p
 # Restrict to hanging hair, keep attachment and hairline fully stationary.
 g=sm(.062,.112,y)*(1-sm(.218,.253,z))
 if g<=1e-10:return p
 # Slender gathering through upper neck, a softer fuller S-shaped body,
 # and narrower feathered tips. Common field keeps meshes/fibers aligned.
 narrow=.09+.20*math.exp(-((z-.142)/.074)**2)+.085*math.exp(-((z+.16)/.065)**2)
 wave=(.007*math.sin(2*math.pi*(.23-z)/.265)+.003*math.sin(2*math.pi*(.23-z)/.121+.4))
 # Smooth upper rear compression avoids the exaggerated rigid bow profile.
 # Below the neck, maintain or increase clearance of the back armor.
 closer=.23*sm(.025,.095,z)*(1-sm(.18,.243,z))
 dy=-closer*max(0,y-.108)+.0055*math.exp(-((z+.039)/.065)**2)
 # Avoid opening bare nape patches below the earcups: retain lateral
 # shoulder-length coverage at the exact measured ray-hit neck zone.
 nape=math.exp(-((z-.111)/.047)**2)*sm(.030,.053,abs(x))
 xg=g*(1-.94*nape)
 outward=.0045*g*nape*(1 if x>=0 else -1)
 q=Vector((x*(1-xg*narrow)+xg*wave+outward,y+g*dy,z))
 return q
def signed(p):
 h,n,_,d=bv.find_nearest(p)
 return (p-h).dot(n) if h is not None else 1.
reports=[];clearance=[];total=0
for o in sorted(objs,key=lambda o:o.name):
 assert o.data.users==1 and not o.data.shape_keys
 inv=o.matrix_world.inverted();world=o.matrix_world
 n=0;maximum=0.;verts=[]
 def apply(points,attr,mesh=False):
  global n,maximum
  for i,k in enumerate(points):
   orig=getattr(k,attr);p=world@Vector(orig[:3]);q=warp(p);d=(q-p).length
   if d<1e-8:continue
   local=inv@q
   if mesh:
    a=signed(p);b=signed(q);verts.append((a,b))
   setattr(k,attr,local if len(orig)==3 else (*local,orig[3]));n+=1;maximum=max(maximum,d)
 if o.type=='MESH':
  apply(o.data.vertices,'co',True);o.data.update()
 else:
  for s in o.data.splines:
   if s.type=='BEZIER':
    for attr in ('co','handle_left','handle_right'):apply(s.bezier_points,attr)
   else:apply(s.points,'co')
  o.data.update_tag()
 if n:
  reports.append({'object':o.name,'type':o.type,'changed_native_coordinates':n,'max_displacement_mm':maximum*1000})
  total+=n
  clearance.extend(verts)
# Only new penetration of vertices originally clearly outside matters here;
# scalp roots are intentionally embedded, and prior overlaps are not represented as repaired.
a,b=np.array(clearance).T
new=(a>.001)&(b<-.0005)
rays=json.load(open('tail-rays-v261.json'))['counts'];target_rays={n:c for n,c in rays.items() if n in {o.name for o in objs}}
out={'actual_baseline_target_ray_hits':sum(target_rays.values()),'actual_baseline_target_ray_counts':target_rays,'baseline':'V261','candidate':'V262','actual_changed_objects':reports,'actual_changed_coordinate_entries':total,'native_meshes_changed':sum(x['type']=='MESH'for x in reports),'native_curve_groups_changed':sum(x['type']=='CURVE'for x in reports),'max_actual_displacement_mm':max(x['max_displacement_mm']for x in reports),'mesh_vertices_actual_body_tested':len(a),'new_body_penetrations_gt_0_5mm_from_previously_clear':int(new.sum()),'prior_signed_clearance_mm_percentiles':(np.percentile(a,[0,5,50,95,100])*1000).tolist(),'after_signed_clearance_mm_percentiles':(np.percentile(b,[0,5,50,95,100])*1000).tolist(),'head_root_fixed_z_ge_m':.253,'anterior_fixed_y_le_m':.062,'old_source_preserved':True,'scope':'native ponytail geometry and fibers; neutral static body clearance only, not full rig or armor collision guarantee'}
(R/'ponytail-volume-study-v262.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items()if k!='actual_changed_objects'},indent=2),flush=True)
assert new.sum()==0, 'new body intrusions; adjust field before candidate'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v262.blend'),compress=True)
