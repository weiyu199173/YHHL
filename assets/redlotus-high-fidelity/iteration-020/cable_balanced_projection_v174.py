import bpy,json,math
from mathutils import Vector
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v173.blend'));s=bpy.context.scene;hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# V171 and V173 actual profile/full renders expose the tradeoff between overly asymmetric front and narrow side. Split the phase offset between true depth and height, keeping exact endpoints and a bounded rear extent. Actual digital ornament geometry only.
config={'High elegant upper loop':(.097,.057,.049,.095,.023),'Wide diagonal rear loop':(.104,-.052,.049,.103,.029),'Lower loose diagonal sweep':(.113,-.109,.046,.105,.030),'Opposite deep wrap':(.105,-.082,-.047,.104,-.028)}
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in hair.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('ponytail','gathered','v165 independent rear','hair base cap','physical rear')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+j for j in p.vertices) for p in me.polygons);ev.to_mesh_clear()
T=BVHTree.FromPolygons(V,F);stats={}
for name,(A,C,D,X,B) in config.items():
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='POLY';M=o.matrix_world;inv=M.inverted();a=M@Vector(sp.points[0].co[:3]);b=M@Vector(sp.points[-1].co[:3])
 Q=[]
 for i in range(241):
  t=i/240;ang=math.tau*t;base=a.lerp(b,t);mid=(a.x+b.x)/2;half=(a.x-b.x)/2;sign=1 if half>0 else -1
  x=mid+half*math.cos(math.pi*t)+sign*X*math.sin(ang)
  y=base.y+A*(1-math.cos(ang))+D*math.sin(ang)*math.sin(math.pi*t)**.7
  z=base.z+C*(1-math.cos(ang))+B*math.sin(ang)*math.sin(math.pi*t)**.55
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
 assert (Q[0]-a).length<1e-9 and (Q[-1]-b).length<1e-9 and max(shifts)<.10
 for v,q in zip(sp.points,Q):v.co=(*(inv@q),1)
 stats[name]={'actual_path_samples':len(Q),'actual_fixed_endpoint_displacement_mm':0,'actual_side_depth_separation_at_quarter_mm':abs(Q[60].y-Q[180].y)*1000,'actual_front_vertical_separation_at_quarter_mm':abs(Q[60].z-Q[180].z)*1000,'actual_max_hair_clearance_depth_shift_mm':max(shifts)*1000,'actual_max_neighbour_distance_mm':max((q-p).length for p,q in zip(Q,Q[1:]))*1000}
assert len(bpy.data.images)==5
s.render.filepath='//v174-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v174.blend'),compress=True);(R/'cable-balanced-projection-study-v174.json').write_text(json.dumps({'actual_existing_independent_curves':stats,'actual_original_anchors_preserved':True,'draft_not_accepted':True},indent=2))
