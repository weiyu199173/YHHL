import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v168.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Source-front close-up has distinct sweeping, richly lit narrow tresses rather than a wide solid
# foreground hair sheet. Actual model-only ray support: several true raised small swept locks
# above existing forehead hair, ending before the eye. No source artwork pixels or face recognition.
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('V17 true fitted continuous hair base cap','V17 separated swept forehead lock','V22 independently swept asymmetric wave','V23 contoured swept root')):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
assert len(V)>1000
T=BVHTree.FromPolygons(V,F)
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.74;b.inputs['Specular IOR Level'].default_value=.37;b.inputs['Coat Weight'].default_value=.08;return m
base=mat('V169 dark burgundy swept front tress',(.031,.006,.013),.41)
mats=[mat('V169 thin physical front hair fiber tint '+str(i),c,r) for i,(c,r) in enumerate([((.024,.0045,.010),.44),((.040,.0075,.017),.38),((.059,.013,.027),.36),((.085,.022,.037),.38)])]
random.seed(169)
# x,z actual model world guides based on reference sweep direction. Independent irregular geometry
# attached to true front hair, tapered to ends well above eyes.
guides=[
 [( .032,.288),(.009,.289),(-.021,.277),(-.049,.257),(-.067,.228),(-.074,.207)],
 [( .025,.281),(.004,.279),(-.023,.266),(-.046,.243),(-.059,.222),(-.064,.206)],
 [( .040,.281),(.023,.280),(.002,.270),(-.026,.251),(-.046,.230),(-.053,.212)],
 [( .029,.271),(.015,.268),(-.006,.258),(-.029,.237),(-.047,.216),(-.052,.202)],
 [( .047,.275),(.037,.270),(.021,.260),(.007,.245),(-.012,.227),(-.028,.214)]]
def cat(a,b,c,d,t):return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
stats=[]
for k,G in enumerate(guides):
 G=[Vector((x,z)) for x,z in G];S=[cat(G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)],j/19) for i in range(len(G)-1) for j in range(19)]+[G[-1]]
 Q=[];miss=0
 for x,z in S:
  p,n,i,d=T.ray_cast(Vector((x,-.65,z)),Vector((0,1,0)))
  if p is None:
   for delta in [-.0015,.0015,-.003,.003]:
    p,n,i,d=T.ray_cast(Vector((x+delta,-.65,z)),Vector((0,1,0)))
    if p is not None:break
  if p is None:miss+=1;Q.append(None);continue
  p.y-=.0016;Q.append(p)
 # Keep longest contiguous supported run only. Do not interpolate across missing hair volume or
 # create visually broken strands. Real support jump limit avoids a sharp path across the face.
 runs=[];run=[]
 for p in Q:
  if p is None or (run and (p-run[-1]).length>.013):
   if run:runs.append(run)
   run=[]
  if p is not None:run.append(p)
 if run:runs.append(run)
 if not runs:continue
 Q=max(runs,key=len)
 if len(Q)<55:continue
 # Local smooth depth only, retain actual original sweeping surface path (no source texture).
 source=[p.copy() for p in Q]
 for i in range(1,len(Q)-1):Q[i].y=.65*source[i].y+.175*(source[i-1].y+source[i+1].y)
 N=len(Q);K=14;w=.0035+(.0007 if k==0 else 0);VV=[];FF=[];frames=[]
 for i,p in enumerate(Q):
  t=i/(N-1);tg=(Q[min(i+1,N-1)]-Q[max(i-1,0)]).normalized();a=tg.cross(Vector((0,1,0))).normalized();b=tg.cross(a).normalized();frames.append((a,b));f=(.20+.8*math.sin(math.pi*t)**.8)*(1-.94*t**4)
  for j in range(K):
   ang=math.tau*j/K;VV.append(p+a*(w*f*math.cos(ang))+b*(w*.30*f*math.sin(ang)))
 for i in range(N-1):
  for j in range(K):
   a=i*K+j;b=i*K+(j+1)%K;FF.append((a,b,b+K,a+K))
 FF.extend([tuple(range(K-1,-1,-1)),tuple((N-1)*K+j for j in range(K))])
 name=f'V169 separate actual swept front contour lock {k}';me=bpy.data.meshes.new(name);me.from_pydata(VV,[],FF);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(base)
 for f in me.polygons:f.use_smooth=True
 cu=bpy.data.curves.new(name+' true fine fibers','CURVE');cu.dimensions='3D';cu.bevel_depth=.000033;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for h in range(85):
  phi=math.tau*h/85+random.uniform(-.04,.04);rr=random.uniform(.95,1.12);sp=cu.splines.new('POLY');sp.points.add(N-1);sp.material_index=random.choices(range(4),[4,5,3,1])[0]
  for i,(v,(p,(a,b))) in enumerate(zip(sp.points,zip(Q,frames))):
   t=i/(N-1);f=(.20+.8*math.sin(math.pi*t)**.8)*(1-.94*t**4);ang=phi+.28*t;q=p+a*(w*f*rr*math.cos(ang))+b*(w*.30*f*rr*math.sin(ang));v.co=(*q,1);v.radius=max(.07,1-.89*t**4)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);stats.append({'actual_lock':k,'contiguous_actual_support_samples':N,'total_miss_samples':miss,'actual_mesh_vertices':len(VV),'actual_fiber_paths':85})
assert len(stats)>=3,len(stats)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v169-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v169.blend'),compress=True)
(R/'front-surface-tress-study-v169.json').write_text(json.dumps({'actual_support_mesh_vertices':len(V),'actual_new_separate_locks':stats,'original_face_and_existing_hair_preserved':True,'draft_not_accepted':True},indent=2))
