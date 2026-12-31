import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v7.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit');dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
col=bpy.data.collections.new('V8 reference-oriented rear armor and garment details');s.collection.children.link(col)
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
black=mat('V8 graphite matte rear flexible carrier',(.018,.022,.027),.55,.18);armor=mat('V8 black hard-surface rear panel',(.026,.034,.043),.30,.69);steel=mat('V8 brushed satin silver rear details',(.52,.57,.63),.29,.84);darksteel=mat('V8 dark titanium rim',(.15,.20,.24),.31,.80);red=mat('V8 rich crimson lacquer shell',(.48,.012,.025),.27,.58);light=mat('V8 red status light',(.88,.004,.008),.24,.1,3.5);cyan=mat('V8 luminous cyan circular rear accent',(.015,.40,.66),.28,.24,2.5)
def hit(x,z,off=.004):
 p,n,k,d=tree.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
 return p+n*off if p is not None else None
def backy(x,z):
 p=hit(x,z,0)
 return p.y if p is not None else .057
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,m,rot=0,bevel=.22):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Rounded independently machined geometry','BEVEL');be.width=min(size)*bevel;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,m,axis=(0,1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine bevel','BEVEL');be.width=min(d*.22,.0014);be.segments=3;return o
def tube(n,pts,r,m,bezier=False,cyclic=False):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.resolution_u=20
 if bezier:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
  for q,p in zip(sp.bezier_points,pts):q.co=p;q.handle_left_type=q.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  for q,p in zip(sp.points,pts):q.co=(*p,1)
 sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def panel(n,rows,m,off=.006,thick=.003):
 # x interval at each z, genuine rear-conforming quad panel with curved cross section
 V=[];F=[];N=25;last=None
 for z,x0,x1 in rows:
  row=[]
  for x in np.linspace(x0,x1,N):
   p=hit(float(x),z,off)
   if p is None:return None
   row.append(p)
  k=len(V);V.extend(row)
  if last is not None:
   for i in range(N-1):F.append([last+i,last+i+1,k+i+1,k+i])
  last=k
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Independent actual shell thickness','SOLIDIFY');so.thickness=thick;so.offset=0;be=o.modifiers.new('Chamfered panel edges','BEVEL');be.width=.0011;be.segments=3
 return o
def path(n,guide,r,m,off=.006):
 pts=[]
 for a,b in zip(guide,guide[1:]):
  for j in range(14):
   t=j/14;pts.append(hit(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,off))
 pts.append(hit(guide[-1][0],guide[-1][1],off));return tube(n,pts,r,m)
# Preserve original independent spine components and solve their hidden-by-body problem by remounting
# against the actual rear surface: long flexible shells follow curvature; round and small rigid ornaments translate as units.
moves=[]
for o in list(s.objects):
 if not o.name.startswith('Independent spine assembly | ') or o.type!='MESH':continue
 bbox=[o.matrix_world@Vector(v) for v in o.bound_box]; center=sum(bbox,Vector())/8
 before=center.y; label=o.name.split('| ')[-1]
 if label in ['back_base','back_rim','side_rails']:
  if o.data.users>1:o.data=o.data.copy()
  inv=o.matrix_world.inverted()
  for v in o.data.vertices:
   p=o.matrix_world@v.co;p.y+=backy(p.x,p.z)-.057+.009;v.co=inv@p
  moves.append((label,'curved'))
 else:
  delta=backy(center.x,center.z)-.057+.009
  o.location.y+=delta;moves.append((label,float(delta)))
# Widen the central lower back-shaped carrier behind the visible spine. This is visual costume cladding only.
panel('Rear central tapered backplate',[(z,-w,w) for z,w in [(-.025,.060),(-.046,.076),(-.080,.088),(-.115,.084),(-.150,.077),(-.196,.061),(-.235,.046),(-.280,.037),(-.330,.034),(-.380,.030),(-.419,.034)]],black,.009,.005)
for sign,tag in [(1,'R'),(-1,'L')]:
 # Long double spine shell rails with fitted brushed edges and individual rectangular decorative red inserts.
 guide=[(sign*x,z) for x,z in [(.066,-.045),(.083,-.072),(.080,-.12),(.072,-.17),(.061,-.21),(.044,-.27),(.032,-.33),(.031,-.397)]]
 path(tag+' rear spine separate silver outline',guide,.0020,darksteel,.017)
 # broad ribbed harness starts closer to neck than previously, genuine surface-fitted narrow strips
 rows=[]
 for z,x,w in [(-.010,.061,.013),(-.035,.075,.015),(-.060,.089,.017),(-.092,.096,.018),(-.126,.098,.018),(-.170,.091,.016),(-.215,.077,.014),(-.255,.066,.013),(-.302,.075,.011),(-.355,.095,.013),(-.409,.119,.015)]:
  a=sign*(x-w);b=sign*(x+w);rows.append((z,min(a,b),max(a,b)))
 panel(tag+' anatomical thick ribbed harness band',rows,black,.010,.0048)
 # old simple ribs retained but hidden; independently authored layered fine blocks follow actual anatomy.
 for o in list(s.objects):
  if o.name.startswith(tag+' rear harness raised rib ') or o.name.startswith(tag+' rear rib silver fastener'):o.hide_render=True;o.hide_viewport=True
 for j,z in enumerate(np.linspace(-.036,-.211,16)):
  x=sign*(.073+.026*math.sin((j/15)*math.pi*.88));p=hit(x,float(z),.018)
  if p:
   box(tag+' separate flexible rear harness rib %02d'%j,p,(.031,.014,.0095),armor,sign*.10)
   box(tag+' rib narrow dark steel trim %02d'%j,p+Vector((0,.008,.002)),(.026,.005,.0035),darksteel,sign*.10)
   if j%4==0:disk(tag+' tiny silver rivet at rear harness rib',p+Vector((sign*.009,.011,-.001)),.0021,.0025,steel)
 for j,z in enumerate(np.linspace(-.096,-.205,11)):
  x=sign*(.055+.013*math.sin(j*.21));p=hit(x,float(z),.022)
  if p:box(tag+' red segmented side status detail %02d'%j,p,(.011,.005,.006),light,sign*.14)
 # Symmetric curved rear wire with actual guides, source signal cable routes visible between shoulder and lower back.
 path(tag+' medium silver rear shoulder cable',[(sign*x,z) for x,z in [(.143,-.050),(.121,-.087),(.110,-.16),(.082,-.211),(.060,-.24),(.040,-.271)]],.0022,steel,.022)
 path(tag+' independent lower dark cable',[(sign*x,z) for x,z in [(.077,-.194),(.096,-.228),(.099,-.267),(.076,-.313),(.043,-.362)]],.0032,armor,.018)
 # rear side utility case on belt with silver edge, decorative only
 p=hit(sign*.124,-.428,.022)
 if p:
  box(tag+' rear hip curved case',p,(.044,.031,.073),armor,sign*.09)
  box(tag+' hip case silver outward band',p+Vector((0,.015,.003)),(.009,.007,.060),steel,sign*.10)
  box(tag+' hip case red detail',p+Vector((sign*.010,.017,-.017)),(.005,.005,.016),red,sign*.1)
  for dx in [-.013,.012]:disk(tag+' rear hip case inset screw',p+Vector((dx,.020,.025)),.0027,.0035,steel)
 # Red pants source: fitted seam lines around upper rear hip, long upper lateral seam and fine cross-thigh seam.
 path(tag+' rear curved hip silver seam',[(sign*x,z) for x,z in [(.046,-.454),(.091,-.478),(.113,-.522),(.145,-.561),(.145,-.61)]],.0014,steel,.005)
 path(tag+' long rear thigh dark contour',[(sign*x,z) for x,z in [(.135,-.58),(.139,-.68),(.126,-.766),(.109,-.855),(.096,-.900)]],.0017,darksteel,.0045)
 path(tag+' rear cross thigh detail',[(sign*x,z) for x,z in [(.053,-.65),(.091,-.658),(.125,-.67),(.14,-.679)]],.0011,darksteel,.005)
 # Rear calf shell follows actual organic calf, replaces visually empty black sock with independently removable surface housing.
 rows=[]
 for z,x,w in [(-1.018,.084,.028),(-1.052,.086,.034),(-1.092,.089,.043),(-1.147,.090,.040),(-1.210,.090,.033),(-1.274,.090,.026),(-1.325,.089,.023)]:
  a=sign*(x-w);b=sign*(x+w);rows.append((z,min(a,b),max(a,b)))
 # visible existing lower boot masks anatomy below -1.30; last valid z limited
 panel(tag+' separate rear calf contoured black shell',rows[:-1],armor,.008,.0043)
 # reference upper rear shin/heel U-shaped silver inset.
 guide=[(sign*x,z) for x,z in [(.055,-1.015),(.057,-1.067),(.067,-1.082),(.100,-1.082),(.114,-1.065),(.113,-1.015)]]
 path(tag+' silver U-shaped upper calf inset rim',guide,.0027,steel,.014)
 rows=[]
 for z,x,w in [(-1.022,.084,.024),(-1.040,.084,.022),(-1.058,.084,.019),(-1.067,.086,.016)]:
  a=sign*(x-w);b=sign*(x+w);rows.append((z,min(a,b),max(a,b)))
 panel(tag+' rear silver upper insert',rows,steel,.011,.0035)
 # joint-side hinge look, no physical function, actual knee surface mounting
 for j,z in enumerate([-.911,-.935,-.964]):
  p=hit(sign*.084,z,.013)
  if p:box(tag+' dark rear knee segmentation '+str(j),p,(.050,.009,.013),armor)
 # tapered long calf seams and small dark rear indicator.
 for sx in [-1,1]:
  path(tag+' calf tapered seam '+str(sx),[(sign*(.084+sx*w),z) for z,w in [(-1.103,.032),(-1.153,.029),(-1.213,.024),(-1.274,.019)]],.0015,darksteel,.013)
 p=hit(sign*.085,-1.268,.015)
 if p:box(tag+' thin rear calf red status strip',p,(.006,.004,.024),red)
 # Rear forearm shell and wraps. body rear rays work for x/z coverage of arm.
 rows=[]
 for z,x,w in [(-.27,.215,.019),(-.31,.225,.025),(-.36,.235,.029),(-.42,.252,.027),(-.486,.263,.020)]:
  a=sign*(x-w);b=sign*(x+w);rows.append((z,min(a,b),max(a,b)))
 panel(tag+' separately detachable rear forearm housing',rows,armor,.009,.0036)
 path(tag+' rear outer forearm silver rim',[(sign*x,z) for x,z in [(.235,-.273),(.25,-.33),(.264,-.40),(.282,-.472)]],.0018,steel,.013)
 p=hit(sign*.261,-.482,.017)
 if p:disk(tag+' rear wrist red marker',p,.0065,.0032,light)
# Rear cyan circular decorative core (visible behind reduced ponytail). Fill remains purely illustrative digital costume.
p=hit(0,-.133,.044)
disk('Rear cyan center luminous face',p,.0105,.003,cyan)
# Waist back center layered silver clasp and rim instead of buried buckle.
p=hit(0,-.431,.023)
if p:
 box('Rear waist central black carrier',p,(.061,.021,.041),armor)
 box('Rear waist bright silver central clasp',p+Vector((0,.015,0)),(.045,.011,.030),steel)
 box('Rear silver clasp inset dark edge',p+Vector((0,.021,-.006)),(.030,.004,.005),darksteel)
# update garment base colors only on posterior surface from hips to knee: prominent deep red from reference.
a=body.data.color_attributes.get('CostumeColor');colors=0
for v in body.data.vertices:
 x,y,z=v.co
 if -.897<z<-.446 and abs(x)<.19 and y>-.010:
  w=smooth((y+.010)/.06)*smooth((-.445-z)/.028)*smooth((z+.897)/.033)
  # narrower black lateral band around outer leg, front remains untouched.
  lateral=smooth((abs(x)-.145)/.032)
  q=np.array([.39,.012,.026])*(1-lateral*.82)+np.array([.025,.028,.033])*(lateral*.82)
  p=np.array(a.data[v.index].color[:3]);p=p*(1-w)+q*w;a.data[v.index].color=(*p,1);colors+=1
# Separate wavy tail profiles: reduce the previous long unified taper covering the core; move coherent lock clusters
# around the upper back and bend ends at differing lengths. Actual individual strand curves are maintained.
locks=0
for o in s.objects:
 if not o.name.startswith('V7 real long wavy lock '):continue
 k=int(o.name.split()[-1]);o.data.bevel_depth=.000045
 for sp in o.data.splines:
  for pt in sp.points:
   x,y,z,w=pt.co;t=max(0,min(1,(.262-z)/.48));v=math.sin(math.pi*t)
   dx=.011*math.sin(2*math.pi*1.28*t+.75*k)*v+(.004*(k-5.5))*v
   pt.co=(x+dx,y+.003*math.sin(2*math.pi*t+.5*k)*v,.262-(.262-z)*(.79+.045*(k%3)),1)
 locks+=1
hair=s.objects.get('Auburn ponytail hair cards')
if hair:
 for v in hair.data.vertices:
  if v.co.y>.060 and v.co.z<.19:
   t=max(0,min(1,(.262-v.co.z)/.48));v.co.x+=.008*math.sin(2*math.pi*t)*math.sin(math.pi*t);v.co.z=.262-(.262-v.co.z)*.82
# Four loose upper layers ending asymmetrically behind shoulder, actual strand groups as thin fibers.
random.seed(216)
mats=[m for m in bpy.data.materials if m.name.startswith('V7 dark wine hair filament')]
for k in range(6):
 cu=bpy.data.curves.new('V8 independently curved side lock '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000042;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 sg=-1 if k<3 else 1;kk=k%3
 for i in range(170):
  sp=cu.splines.new('POLY');sp.points.add(53);sp.material_index=random.randrange(len(mats));off=random.uniform(-.004,.004);dy=random.uniform(-.004,.004);length=random.uniform(.29,.36)
  for j,pt in enumerate(sp.points):
   t=j/53;w=math.sin(math.pi*t)**.72; x=sg*(.010+(.039+.011*kk)*w+.013*math.sin(2*math.pi*t+kk)*w)+off*w
   y=.117+.040*math.sin(math.pi*.88*t)+.006*kk+dy*w;z=.256-length*t
   pt.co=(x,y,z,1);pt.radius=max(.08,(1-t)**.35)
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# Honor the original color scheme; balance overly red rear lighting to expose mechanical details.
for o in s.objects:
 if o.type=='LIGHT' and 'Back rim' in o.name:o.data.energy*=.72;o.data.color=(1,.60,.64)
# Preserve clean packed sources and independent editable structure.
assert all(i.packed_file for i in bpy.data.images)
assert len(bpy.data.images)==5
bpy.data.orphans_purge(do_recursive=True)
s.cycles.use_denoising=False;s.cycles.samples=32;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v8-back.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v8.blend'),compress=True)
(R/'rear-study-v8.json').write_text(json.dumps({'spine_parts_remounted':len(moves),'rear_suit_color_vertices':colors,'existing_hair_lock_groups_reshaped':locks,'additional_side_hair_fibers':1020,'new_detail_collection_objects':len(col.objects),'status':'unaccepted working digital costume, measured mounting not final fidelity'},indent=2))
camera=s.camera
for name,loc,target in [('back',(0,3.7,-.54),(0,0,-.54)),('rear-quarter',(2.2,3.0,-.51),(0,0,-.54)),('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54))]:
 camera.location=loc;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=2.02;camera.data.dof.use_dof=False;s.render.filepath=str(R/('v8-'+name+'.png'));bpy.ops.render.render(write_still=True)
