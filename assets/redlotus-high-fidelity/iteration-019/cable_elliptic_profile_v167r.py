import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v166.blend'));s=bpy.context.scene;hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# The real V167 profile preview revealed that manually paired spline guides still produced
# sharp overlapping rear tips. This revision uses explicit smooth spatial elliptical path
# loops; a nonzero z sine component keeps both side-projected branches apart at the far rear.
# Separate decorative paths, exact prior anchored endpoints, no functional component.
config={
 'High elegant upper loop':(.112,.057,.056,.095),
 'Wide diagonal rear loop':(.119,-.052,.067,.103),
 'Lower loose diagonal sweep':(.131,-.109,.068,.105),
 'Opposite deep wrap':(.121,-.082,-.074,.104)}
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in hair.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('ponytail','gathered','v165 independent rear','hair base cap','physical rear')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+j for j in p.vertices) for p in me.polygons);ev.to_mesh_clear()
T=BVHTree.FromPolygons(V,F)
stats={}
for name,(A,C,B,X) in config.items():
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='BEZIER';M=o.matrix_world;inv=M.inverted();a=M@sp.bezier_points[0].co;b=M@sp.bezier_points[-1].co
 Q=[]
 for i in range(241):
  t=i/240;ang=math.tau*t;mid=(a.x+b.x)/2;half=(a.x-b.x)/2;sign=1 if half>0 else -1
  x=mid+half*math.cos(math.pi*t)+sign*X*math.sin(ang)
  base=a.lerp(b,t);y=base.y+A*(1-math.cos(ang));z=base.z+C*(1-math.cos(ang))+B*math.sin(ang)
  Q.append(Vector((x,y,z)))
 Q[0]=a.copy();Q[-1]=b.copy()
 shifts=[]
 for j,q in enumerate(Q):
  t=j/240;h,n,k,d=T.ray_cast(Vector((q.x,.8,q.z)),Vector((0,-1,0)));w=min(1,max(0,(t-.07)/.10),max(0,(.93-t)/.10))
  shifts.append(max(0,h.y+.006-q.y)*w if h is not None and q.y>.035 else 0)
 raw=shifts[:]
 for i in range(len(shifts)):
  shifts[i]=max(raw[j]*max(0,1-abs(i-j)/16)**2 for j in range(max(0,i-15),min(len(raw),i+16)))
 shifts[0]=shifts[-1]=0
 for q,d in zip(Q,shifts):q.y+=d
 assert (Q[0]-a).length<1e-9 and (Q[-1]-b).length<1e-9
 assert max(shifts)<.08,(name,max(shifts))
 o.data.splines.remove(sp);sp=o.data.splines.new('POLY');sp.points.add(len(Q)-1)
 for v,q in zip(sp.points,Q):v.co=(*(inv@q),1)
 # Actual numerical side projected curvature at the far rear: distance between curve at
 # t=.40 and t=.60 (same nominal depth), showing branches no longer collapse to a pointed hairline.
 side_sep=abs(Q[96].z-Q[144].z)
 stats[name]={'actual_3d_path_samples':len(Q),'fixed_endpoint_displacement_mm':0,'maximum_actual_hair_depth_correction_mm':max(shifts)*1000,'actual_side_branch_separation_near_back_mm':side_sep*1000,'actual_max_successive_sample_distance_mm':max((q-p).length for p,q in zip(Q,Q[1:]))*1000}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v167r-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v167r.blend'),compress=True)
(R/'cable-elliptic-profile-study-v167r.json').write_text(json.dumps({'actual_independent_curves':stats,'actual_rejected_v167_side_guide_due_to_sharp_overlaps':True,'draft_not_accepted':True},indent=2))
