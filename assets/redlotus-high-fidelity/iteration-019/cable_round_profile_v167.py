import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v166.blend'));s=bpy.context.scene;hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# True V165 side silhouette revealed narrow angular rear points; the user's side reference instead
# has broad smooth curved loops surrounding the back of the head/shoulder. Reconstruct actual paths
# spatially, retaining exact original fixed endpoints and separate decorative curves.
guide={
 'High elegant upper loop':[(.172,.058,.230),(.186,.128,.286),(.115,.182,.328),(0,.159,.337),(-.116,.223,.304),(-.188,.225,.255),(-.173,.106,.218)],
 'Wide diagonal rear loop':[(.194,.067,.212),(.226,.145,.177),(.177,.227,.111),(0,.251,.071),(-.177,.220,.056),(-.225,.142,.099),(-.190,.063,.155)],
 'Lower loose diagonal sweep':[(-.199,.065,.128),(-.228,.137,.054),(-.169,.218,-.038),(0,.268,-.100),(.166,.236,-.069),(.228,.163,.014),(.200,.075,.085)],
 'Opposite deep wrap':[(.190,.049,.136),(.217,.118,.063),(.150,.205,-.020),(0,.234,-.039),(-.146,.236,.029),(-.220,.157,.101),(-.205,.064,.168)]}
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in hair.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('ponytail','gathered','v165 independent rear','hair base cap','physical rear')):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
assert len(V)>10000
T=BVHTree.FromPolygons(V,F)
def cat(a,b,c,d,t):return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
stats={}
for name,G in guide.items():
 o=s.objects[name];sp=o.data.splines[0];assert sp.type=='BEZIER'
 M=o.matrix_world;inv=M.inverted();old=[M@v.co for v in sp.bezier_points];P=[old[0]]+[Vector(v) for v in G]+[old[-1]]
 Q=[cat(P[max(0,i-1)],P[i],P[i+1],P[min(8,i+2)],j/24) for i in range(8) for j in range(24)]+[P[-1]]
 # Measured real rear hair volume clearance. Move the actual cable outward in rear depth only
 # when the rear-view ray encounters hair ahead of it, then smooth the required clearance field.
 margins=[]
 for j,q in enumerate(Q):
  t=j/(len(Q)-1);h,n,k,d=T.ray_cast(Vector((q.x,.8,q.z)),Vector((0,-1,0)))
  w=min(1,max(0,(t-.06)/.10),max(0,(.94-t)/.10))
  margins.append(max(0,h.y+.007-q.y)*w if h is not None and q.y>.035 else 0)
 # Expand local clearance over nearby samples with a gentle compact falloff, preserving real endpoints.
 raw=margins[:]
 for i in range(len(margins)):
  margins[i]=max(raw[j]*max(0,1-abs(i-j)/13)**2 for j in range(max(0,i-12),min(len(raw),i+13)))
 margins[0]=margins[-1]=0
 for q,shift in zip(Q,margins):q.y+=shift
 assert (Q[0]-old[0]).length<1e-8 and (Q[-1]-old[-1]).length<1e-8
 assert max(margins)<.10,(name,max(margins))
 # Editable dense actual curve centerline; physical cross-section and materials from previous model retained.
 o.data.splines.remove(sp);sp=o.data.splines.new('POLY');sp.points.add(len(Q)-1)
 for v,q in zip(sp.points,Q):v.co=(*(inv@q),1)
 stats[name]={'actual_path_samples':len(Q),'actual_fixed_endpoint_displacement_mm':0,'actual_hair_clearance_corrections':sum(m>.0001 for m in margins),'maximum_actual_depth_correction_mm':max(margins)*1000,'original_curve_radius_mm':o.data.bevel_depth*1000,'max_successive_sample_distance_mm':max((a-b).length for a,b in zip(Q,Q[1:]))*1000}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v167-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v167.blend'),compress=True);(R/'cable-round-profile-study-v167.json').write_text(json.dumps({'actual_independent_curves':stats,'actual_original_hair_support_vertices':len(V),'draft_not_accepted':True},indent=2))
