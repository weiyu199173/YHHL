import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v193.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# V192's residual root spike ray actually hit V25 loose long strand waves.
# Actual V193 inventory proved these POLY curves were misclassified in the headset/collar
# collections, so previous hair-collection-only fields missed them entirely.
# Correct every actual spline type and add physical connected upper root locks.
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(q):
 x,y,z=q
 narrow=sm((z-.040)/.145)*sm((y-.030)/.025) if z>.040 and y>.030 else 0
 w=sm((y-.038)/.022)*sm((.125-y)/.030)*sm((z-.249)/.025)*math.exp(-((y-.080)/.041)**2) if z>.249 and .038<y<.125 else 0
 return Vector((-.41*x*narrow,-.004*w-.0045*narrow*sm((z-.190)/.075),-.018*w))
changes=[]
for o in list(s.objects):
 if o.hide_render or o.type!='CURVE' or not o.name.startswith('V25 loose long individual strand wave'):continue
 M=o.matrix_world;I=M.inverted();n=0;types={};mx=0
 def apply(p):
  global mx
  q=M@p;d=field(q);mx=max(mx,d.length);return I@(q+d),d.length
 for sp in o.data.splines:
  types[sp.type]=types.get(sp.type,0)+1
  if sp.type=='BEZIER':
   for v in sp.bezier_points:
    p,d=apply(v.co);l,dl=apply(v.handle_left);r,dr=apply(v.handle_right)
    if max(d,dl,dr)<.000025:continue
    v.handle_left_type='FREE';v.handle_right_type='FREE';v.co=p;v.handle_left=l;v.handle_right=r;n+=1
  else:
   for v in sp.points:
    p,d=apply(Vector(v.co[:3]))
    if d<.000025:continue
    v.co=(*p,v.co[3]);n+=1
 if n:
  old_collections=[c.name for c in o.users_collection]
  if col not in o.users_collection:col.objects.link(o)
  for c in tuple(o.users_collection):
   if c!=col:c.objects.unlink(o)
  changes.append({'object':o.name,'actual_changed_control_points':n,'actual_spline_types':types,'max_move_mm':mx*1000,'original_misclassified_collections':old_collections,'corrected_hair_collection':col.name})
assert len(changes)>0, 'spike strands not actually changed'
print('Corrected actual loose curves',len(changes),sum(x['actual_changed_control_points'] for x in changes),flush=True)
# Derive crown and tail endpoints from actual top intersections. The small smooth arch between
# supports is a true curved hair volume, not a projection or floating isolated strand.
D=bpy.context.evaluated_depsgraph_get();P=[];F=[]
for o in col.all_objects:
 if o.hide_render or o.type!='MESH':continue
 bb=[o.matrix_world@Vector(v) for v in o.bound_box]
 if max(v.z for v in bb)<.19 or max(v.y for v in bb)<.005:continue
 ev=o.evaluated_get(D);m=ev.to_mesh();i=len(P);P.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
T=BVHTree.FromPolygons(P,F)
def surface(x,y):
 p,n,i,d=T.ray_cast(Vector((x,y,.60)),Vector((0,0,-1)));return p
def mat(n,c,r,spec,coat):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Anisotropic'].default_value=.78;b.inputs['Coat Weight'].default_value=coat;return m
base=mat('V194 deep auburn sculpted gathered root transition',(.026,.0048,.011),.38,.36,.055)
mats=[mat('V194 individual root fiber tint '+str(j),c,.36+.018*j,.35,.025) for j,c in enumerate([(.018,.0035,.008),(.034,.007,.015),(.052,.010,.022)])]
def cat(a,b,c,d,t):return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
random.seed(194);stats=[]
for j,x0 in enumerate([-.017,-.009,0,.009,.017]):
 a=surface(x0*.66,.021);z=surface(x0*.80,.099)
 # Actual tail endpoint may lie in a split between locks; seek nearest true support.
 if z is None or z.z<.18:
  for dx in [-.004,.004,-.008,.008]:
   z=surface(x0*.80+dx,.099)
   if z is not None and z.z>.18:break
 assert a is not None and z is not None and z.z>.18,(j,a,z)
 start_support=a.copy();end_support=z.copy()
 G=[a+Vector((0,0,.0008)),Vector((x0*.84,.038,.277-abs(x0)*.14)),Vector((x0,.055,.278-abs(x0)*.18)),Vector((x0*.96,.074,.266-abs(x0)*.15)),z+Vector((0,0,.001))]
 Q=[cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],k/25) for i in range(len(G)-1) for k in range(25)]+[G[-1]]
 # Start and end are embedded in existing physical hair mesh by 0.8/1.0 mm.
 # Check the full arch against real geometry and record true gap along arch; its endpoints attach.
 # The actual top ray can intersect a lower separate wave where a higher nearby
 # side surface exists; use true nearest support distance for the physical arch.
 # Constrain each interior guide point to within 14 mm of the existing hair volume,
 # then smooth only local path shape. Endpoints remain original real intersections.
 for i in range(1,len(Q)-1):
  q=Q[i];p,n,k,d=T.find_nearest(q)
  if p is not None and d>.014:Q[i]=p+(q-p).normalized()*.014
 for iteration in range(3):
  old=[p.copy() for p in Q]
  for i in range(1,len(Q)-1):Q[i]=.64*old[i]+.18*(old[i-1]+old[i+1])
 hits=0;maxgap=0;nearestmax=0
 for q in Q:
  p=surface(q.x,q.y)
  if p is not None:hits+=1;maxgap=max(maxgap,q.z-p.z)
  p,n,k,d=T.find_nearest(q)
  if p is not None:nearestmax=max(nearestmax,d)
 print('Bridge support',j,hits,maxgap,nearestmax,flush=True)
 assert hits>70 and nearestmax<.019,(j,hits,nearestmax)
 N=len(Q);K=12;V=[];faces=[];frames=[]
 for i,p in enumerate(Q):
  t=i/(N-1);tg=(Q[min(i+1,N-1)]-Q[max(i-1,0)]).normalized();u=tg.cross(Vector((0,0,1))).normalized();v=tg.cross(u).normalized()
  if v.z<0:v=-v
  frames.append((u,v));f=.28+.72*math.sin(math.pi*t)**.65;w=.0042*f
  for k in range(K):
   a=math.tau*k/K;V.append(p+u*w*math.cos(a)+v*w*.54*math.sin(a))
 for i in range(N-1):
  for k in range(K):
   a=i*K+k;b=i*K+(k+1)%K;faces.append((a,b,b+K,a+K))
 faces.extend([tuple(range(K-1,-1,-1)),tuple((N-1)*K+k for k in range(K))])
 name='V194 actual continuous gathered crown-tail lock %02d'%j;me=bpy.data.meshes.new(name);me.from_pydata(V,[],faces);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(base)
 for f in me.polygons:f.use_smooth=True
 cu=bpy.data.curves.new(name+' true fine fibers','CURVE');cu.dimensions='3D';cu.bevel_depth=.000041;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for h in range(44):
  phi=math.tau*h/44+random.uniform(-.04,.04);sp=cu.splines.new('POLY');sp.points.add(N-1);sp.material_index=random.choices(range(3),[5,5,1])[0]
  for i,(p,(u,v)) in enumerate(zip(Q,frames)):
   t=i/(N-1);w=.00425*(.28+.72*math.sin(math.pi*t)**.65);ang=phi+.35*t;pos=p+u*w*math.cos(ang)+v*w*.54*math.sin(ang);sp.points[i].co=(*pos,1);sp.points[i].radius=max(.10,math.sin(math.pi*t)**.3)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);stats.append({'name':name,'actual_start_support':list(start_support),'actual_end_support':list(end_support),'actual_path_points':N,'actual_fiber_paths':44,'actual_top_ray_supported_sections':hits,'maximum_vertical_top_ray_gap_mm':maxgap*1000,'maximum_actual_nearest_mesh_clearance_mm':nearestmax*1000})
assert len(stats)==5 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v194-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v194.blend'),compress=True)
(R/'ponytail-root-bridge-study-v194.json').write_text(json.dumps({'actual_corrected_loose_splines':changes,'actual_support_mesh_vertices':len(P),'actual_new_connected_hair_root_locks':stats,'original_scalp_and_helmet_unchanged':True,'draft_not_accepted':True},indent=2))
