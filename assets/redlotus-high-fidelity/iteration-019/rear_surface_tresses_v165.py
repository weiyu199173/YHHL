import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v164.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Real rear render V163 looks too flat and densely uniform compared with the reference's layered
# long burgundy waves. Fit small, separate flowing surface locks actually outside the old hair
# volumes, not another broad solid sheet. Root and existing ornaments unchanged.
dg=bpy.context.evaluated_depsgraph_get();P=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V113 physical rear burgundy flowing sculpted ridge')):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();i=len(P);P.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
assert len(P)>10000
T=BVHTree.FromPolygons(P,F)
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.76;b.inputs['Specular IOR Level'].default_value=.39;b.inputs['Coat Weight'].default_value=.07;return m
base=mat('V165 dark burgundy surface tress core',(.032,.007,.016),.43)
mats=[mat('V165 actual natural auburn fiber tint '+str(i),c,r) for i,(c,r) in enumerate([((.026,.005,.011),.43),((.042,.008,.018),.39),((.066,.013,.027),.36),((.087,.020,.038),.35)])]
random.seed(165);stats=[]
# Different physical lock paths terminate before the core so that previous blue ornament stays exposed.
guides=[(-.050,.225,-.166,.021,1.1,.0060),(-.030,.242,-.178,.020,2.4,.0058),(-.010,.248,-.189,.016,.0,.0060),(.012,.246,-.167,.018,1.9,.0055),(.035,.235,-.181,.017,3.4,.0057),(.052,.221,-.139,.013,4.0,.0049)]
for k,(xc,zhi,zlo,amp,phase,width) in enumerate(guides):
 Q=[];miss=0
 for j in range(142):
  t=j/141;z=zhi+(zlo-zhi)*t;x=xc*(.53+.47*math.sin(math.pi*t/2))+amp*math.sin(3.5*math.pi*t+phase)*math.sin(math.pi*t)**.84
  p,n,idx,d=T.ray_cast(Vector((x,.8,z)),Vector((0,-1,0)))
  if p is None:
   for delta in [.002,-.002,.004,-.004,.007,-.007]:
    p,n,idx,d=T.ray_cast(Vector((x+delta,.8,z)),Vector((0,-1,0)))
    if p is not None:break
  if p is None:miss+=1;continue
  # Actual outer rear support, slight layered offset, not flattened projection.
  p.y+=.0024+.0018*math.sin(math.pi*t);Q.append(p)
 if len(Q)<115:continue
 # Smooth local high-frequency ray support fluctuations without flattening overall natural wave.
 for j in range(2,len(Q)-2):
  avg=(Q[j-2]+Q[j-1]+Q[j]+Q[j+1]+Q[j+2])/5
  Q[j].y=.65*Q[j].y+.35*avg.y
 n=len(Q);K=16;V=[];F=[];frames=[]
 for j,p in enumerate(Q):
  tangent=(Q[min(j+1,n-1)]-Q[max(j-1,0)]).normalized();a=tangent.cross(Vector((0,1,0))).normalized();b=tangent.cross(a).normalized();frames.append((a,b));t=j/(n-1);f=(.18+.82*math.sin(math.pi*t)**.7)*(1-.94*t**3)
  for l in range(K):
   ang=math.tau*l/K;V.append(p+a*(width*f*math.cos(ang))+b*(width*.42*f*math.sin(ang)))
 for i in range(n-1):
  for j in range(K):
   a=i*K+j;b=i*K+(j+1)%K;F.append((a,b,b+K,a+K))
 F.extend([tuple(range(K-1,-1,-1)),tuple((n-1)*K+j for j in range(K))])
 name=f'V165 independent rear flowing supported burgundy lock {k}';me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(base)
 for f in me.polygons:f.use_smooth=True
 cu=bpy.data.curves.new(name+' genuine separated fiber paths','CURVE');cu.dimensions='3D';cu.bevel_depth=.000034;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 for h in range(100):
  phi=math.tau*h/100+random.uniform(-.025,.025);rr=random.uniform(.95,1.12);sp=cu.splines.new('POLY');sp.points.add(n-1);sp.material_index=random.choices(range(4),[5,5,3,1])[0]
  for j,(v,(p,(a,b))) in enumerate(zip(sp.points,zip(Q,frames))):
   t=j/(n-1);f=(.18+.82*math.sin(math.pi*t)**.7)*(1-.94*t**3);ang=phi+.55*t;pos=p+a*(width*f*rr*math.cos(ang))+b*(width*.42*f*rr*math.sin(ang));v.co=(*pos,1);v.radius=max(.08,1-.90*t**4)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);stats.append({'actual_independent_lock':k,'actual_rear_support_hits':n,'misses':miss,'actual_core_vertices':len(V),'actual_individual_fibers':100})
assert len(stats)>=4,len(stats)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v165-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v165.blend'),compress=True)
(R/'rear-surface-tress-study-v165.json').write_text(json.dumps({'actual_support_volume_vertices':len(P),'actual_independent_locks':stats,'original_ponytail_structure_preserved':True,'draft_not_accepted':True},indent=2))
