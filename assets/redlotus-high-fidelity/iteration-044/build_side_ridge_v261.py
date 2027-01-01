"""Real side-visible V52 ridge relief and matching filaments.
Use actual fitted V17 hair cap as a 3D support (not a texture or target photo).
The same spatial field moves all seven ridge surfaces and corresponding fibers;
protect front swept hair outline and existing crown peak."""
import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v260.blend'));dg=bpy.context.evaluated_depsgraph_get()
cap=bpy.data.objects['V17 true fitted continuous hair base cap'];ev=cap.evaluated_get(dg);me=ev.to_mesh();vs=[cap.matrix_world@v.co for v in me.vertices];bvh=BVHTree.FromPolygons(vs,[tuple(p.vertices)for p in me.polygons])
rays=json.load(open('side-ridge-rays-before-v261.json'));d={n:c for n,c in rays['counts'].items()if n.startswith('V52 contoured crest ridge')};assert len(d)==7
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
objects=[o for o in hair.all_objects if o.name in d or o.name.startswith('V52 continuous crest strand family')or o.name.startswith('V258 independent surface microbundles V52')]
assert len(objects)==15,len(objects)
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def warp(p):
 x,y,z=p
 # local side strip region; no change to anterior hairline y<=-.123m,
 # central crest and highest points of the newly corrected crown.
 w=smooth(.019,.043,-x)*smooth(-.123,-.099,y)*smooth(.215,.237,z)*(1-smooth(.280,.296,z))
 if w<1e-8:return p,0.,None,None
 hit,n,idx,dist=bvh.find_nearest(p)
 if hit is None or dist<.00085:return p,0.,None,None
 delta=p-hit;normal=delta.dot(n)
 if normal<.00075 or normal<.30*dist:return p,0.,None,None
 # Retain a genuine raised hair surface, rather than flattening into scalp;
 # reduce exaggerated visible crest ridge relief over a broad side zone.
 move=min(.0056,.72*(dist-.00085))*w
 q=p-delta.normalized()*move
 return q,move,dist,dist-move
def deform(data,prop,ob):
 n=0;mx=0.;ds=[];after=[];inv=ob.matrix_world.inverted()
 for k in data:
  orig=getattr(k,prop);p=ob.matrix_world@Vector(orig[:3]);q,d,a,b=warp(p)
  if d>1e-8:
   local=inv@q;setattr(k,prop,local if len(orig)==3 else (*local,orig[3]));n+=1;mx=max(mx,d);ds.append(a*1000);after.append(b*1000)
 return n,mx*1000,ds,after
reports=[];total=0
for o in sorted(objects,key=lambda q:q.name):
 assert o.data.users==1 and not o.data.shape_keys
 tests=[]
 if o.type=='MESH':tests.append(deform(o.data.vertices,'co',o));o.data.update()
 elif o.type=='CURVE':
  for s in o.data.splines:
   if s.type=='BEZIER':
    for attr in ('co','handle_left','handle_right'):tests.append(deform(s.bezier_points,attr,o))
   else:tests.append(deform(s.points,'co',o))
  o.data.update_tag()
 else:raise ValueError(o.type)
 n=sum(x[0]for x in tests);mx=max(x[1]for x in tests);bf=[z for x in tests for z in x[2]];af=[z for x in tests for z in x[3]]
 if n>0:
  total+=n;reports.append({'object':o.name,'type':o.type,'changed_native_coordinates':n,'max_displacement_mm':mx,'nearest_cap_distance_before_mm':[min(bf),float(np.median(bf)),max(bf)],'predicted_same_support_distance_after_mm':[min(af),float(np.median(af)),max(af)]})
assert len(reports)>=10 and total>1000
out={'baseline':'V260','candidate':'V261','actual_source_ray_mesh_hits':d,'actual_support_mesh':cap.name,'actual_changed_objects':reports,'actual_changed_coordinate_entries':total,'native_meshes_changed':sum(x['type']=='MESH'for x in reports),'native_curve_groups_changed':sum(x['type']=='CURVE'for x in reports),'max_actual_displacement_mm':max(x['max_displacement_mm']for x in reports),'min_predicted_retained_support_distance_mm':min(x['predicted_same_support_distance_after_mm'][0] for x in reports),'fixed_anterior_hairline_y_le_m':-.123,'fixed_upper_crown_z_ge_m':.296,'old_source_preserved':True}
(R/'side-ridge-relief-study-v261.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items()if k!='actual_changed_objects'},indent=2))
ev.to_mesh_clear();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v261.blend'),compress=True)
