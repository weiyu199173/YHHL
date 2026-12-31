import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v184.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# The source has a sequence of small separate highlights flowing back over the crown.
# Build real curved hairs on the actual modeled sweep, not flat hair cards or photo projection.
D=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('V17 true fitted continuous hair base cap','V17 separated swept forehead lock','V22 independently swept asymmetric wave','V23 contoured swept root','V117 independently sculpted supported front hair wave','V169 separate actual swept front contour lock')):continue
 ev=o.evaluated_get(D);m=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
assert len(V)>5000
T=BVHTree.FromPolygons(V,F)
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.42;return m
mats=[mat('V185 actual fine crown fiber '+str(i),c,r) for i,(c,r) in enumerate([((.028,.006,.011),.37),((.042,.009,.017),.34),((.065,.016,.028),.32),((.087,.023,.040),.34)])]
random.seed(185)
# Slightly fan and separate hair rows. Actual support queried for every point.
guides=[
 [(.028,.280),(.009,.281),(-.013,.272),(-.036,.256),(-.055,.236),(-.066,.213)],
 [(.035,.278),(.018,.277),(-.004,.268),(-.029,.249),(-.049,.230),(-.056,.212)],
 [(.040,.274),(.025,.272),(.004,.263),(-.020,.244),(-.039,.226),(-.049,.209)],
 [(.045,.271),(.034,.267),(.016,.258),(-.001,.244),(-.022,.222),(-.035,.208)],
 [(.050,.270),(.039,.264),(.023,.255),(.009,.241),(-.009,.224),(-.020,.211)]]
def cat(a,b,c,d,t):return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
stats=[]
for k,G in enumerate(guides):
 G=[Vector(q) for q in G];S=[cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],j/18) for i in range(len(G)-1) for j in range(18)]+[G[-1]]
 cu=bpy.data.curves.new('V185 physically separated swept crown fiber group %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000048;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 total=0;accepted=0;misses=0;maxgap=0
 for j in range(36):
  delta=(j-17.5)*.00021+random.uniform(-.00008,.00008);phase=random.uniform(0,6.28);out=[];run=[];w=random.uniform(.00045,.00097)
  for h,(x,z) in enumerate(S):
   t=h/(len(S)-1);x+=delta*(.62+.38*math.sin(math.pi*t));z+=delta*.55+.00018*math.sin(4*t+phase)
   p,n,i,d=T.ray_cast(Vector((x,-.65,z)),Vector((0,1,0)))
   if p is None or (run and (p-run[-1]).length>.009):
    if run:out.append(run)
    run=[]
    if p is None:misses+=1;continue
   p.y-=w*max(.22,math.sin(math.pi*t)**.45);run.append(p)
  if run:out.append(run)
  if not out:continue
  Q=max(out,key=len)
  if len(Q)<38:continue
  source=[p.copy() for p in Q]
  for h in range(1,len(Q)-1):Q[h].y=.68*source[h].y+.16*(source[h-1].y+source[h+1].y)
  sp=cu.splines.new('POLY');sp.points.add(len(Q)-1);sp.material_index=random.choices(range(4),[3,6,4,1])[0]
  for h,(v,p) in enumerate(zip(sp.points,Q)):t=h/(len(Q)-1);v.co=(*p,1);v.radius=max(.08,math.sin(math.pi*t)**.5)*(1-.55*t**4)
  total+=len(Q);accepted+=1;maxgap=max(maxgap,max((a-b).length for a,b in zip(Q,Q[1:])))
 if accepted<10:bpy.data.curves.remove(cu);continue
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);stats.append({'actual_fiber_group':k,'actual_supported_fiber_paths':accepted,'actual_points':total,'discarded_missing_samples':misses,'maximum_actual_path_segment_mm':maxgap*1000})
print('SUPPORTED',stats,flush=True)
assert len(stats)>=3 and sum(x['actual_supported_fiber_paths'] for x in stats)>75
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v185-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v185.blend'),compress=True)
(R/'crown-fine-fiber-study-v185.json').write_text(json.dumps({'actual_support_mesh_vertices':len(V),'actual_new_independent_fiber_groups':stats,'existing_hair_and_face_preserved':True,'no_reference_pixels':True,'draft_not_accepted':True},indent=2))
