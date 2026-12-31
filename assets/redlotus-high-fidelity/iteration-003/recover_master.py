import bpy,math,random,numpy as np,json,hashlib
from mathutils import Vector, Matrix
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'makehuman-source/makehuman/data';A=R/'mh-assets';M=R/'modules'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def parse(path):
 v=[];uv=[];f=[];g=''
 for l in path.open():
  a=l.split()
  if not a:continue
  if a[0]=='v':v.append([float(x) for x in a[1:4]])
  elif a[0]=='vt':uv.append(tuple(float(x) for x in a[1:3]))
  elif a[0]=='g':g=' '.join(a[1:])
  elif a[0]=='f':
   items=[x.split('/') for x in a[1:]];f.append((g,[int(x[0])-1 for x in items],[int(x[1])-1 if len(x)>1 and x[1] else -1 for x in items]))
 return np.array(v),uv,f
base,uv,faces=parse(D/'3dobjs/base.obj');V=base.copy()
for name,w in [('macrodetails/asian-female-young',.70),('macrodetails/caucasian-female-young',.30),('macrodetails/universal-female-young-averagemuscle-averageweight',1.0),('head/head-oval',.23)]:
 for l in (D/'targets'/(name+'.target')).open():
  a=l.split()
  if len(a)==4 and a[0].isdigit():V[int(a[0])]+=w*np.array([float(x) for x in a[1:]])
groups={}
for g,f,_ in faces:groups.setdefault(g,set()).update(f)
ids=sorted(groups['body']);ys=V[ids,1];scale=1.70/(ys.max()-ys.min());top=ys.max()
def conv(p):return Vector((p[0]*scale,-(p[2]-.35)*scale,.28+(p[1]-top)*scale))
def joint(name):return conv(V[list(groups[name])].mean(0))
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
J={}
for sign,key in [(1,'l'),(-1,'r')]:
 sh=joint('joint-'+key+'-shoulder');el=joint('joint-'+key+'-elbow');wr=joint('joint-'+key+'-hand')
 ts=Vector((sign*.177,sh.y,sh.z));te=Vector((sign*.208,-.02,-.248));tw=Vector((sign*.268,-.038,-.507))
 q1=(el-sh).rotation_difference(te-ts);q2=(wr-el).rotation_difference(tw-te);n1=(el-sh).length;n2=(wr-el).length
 J[sign]=(sh,el,wr,ts,te,tw,q1,q2,(te-ts).length/n1,(tw-te).length/n2)
def pose(p):
 o=conv(p);sg=1 if o.x>=0 else -1;sh,el,wr,ts,te,tw,q1,q2,k1,k2=J[sg]
 a=o.copy()
 # Apply rotation only to anatomically extended arm, with shoulder blend and elbow seam blend.
 if abs(o.x)>.138 and o.z>-.57:
  t=(o-sh).dot((el-sh).normalized())/(el-sh).length
  a1=ts+q1@((o-sh)*k1);a2=te+q2@((o-el)*k2)
  w2=smooth((t-.83)/.34)
  w=smooth((abs(o.x)-.142)/.057)
  # The torso never enters the extended arm envelope at hip height.
  if o.z<-.31:w*=smooth((abs(o.x)-.205)/.070)
  a=o.lerp(a1.lerp(a2,w2),w)
 # bring legs closer into reference neutral standing position
 if o.z<-.52 and abs(o.x)<.27:
  shift=.060*smooth((-o.z-.53)/.43)+.020*smooth((-o.z-1.0)/.25)
  a.x-=sg*shift*smooth(abs(o.x)/.055)
 return a
def material(name,c,rough=.4,metal=0,e=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
 return m
def texture(name,path,tint=(1,1,1),rough=.46,alpha=False):
 m=material(name,tint,rough);nt=m.node_tree;b=nt.nodes.get('Principled BSDF');im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(path));im.image.pack()
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);nt.links.new(im.outputs['Color'],mix.inputs[1]);nt.links.new(mix.outputs['Color'],b.inputs['Base Color'])
 if alpha:nt.links.new(im.outputs['Alpha'],b.inputs['Alpha'])
 return m
skin=texture('CC0 skin – native UV',A/'skins/young_asian_female/young_lightskinned_female_diffuse3.png',(.95,.92,.94),.49)
skin.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.075
suit=material('Synthetic red and black flexible suit',(.45,.026,.038),.39,.12);nt=suit.node_tree;b=nt.nodes.get('Principled BSDF');vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='CostumeColor';nt.links.new(vc.outputs['Color'],b.inputs['Base Color'])
tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=650;tex.inputs['Detail'].default_value=2;coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],tex.inputs['Vector']);bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.00023;nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
red=material('Red lacquer decorative parts',(.44,.017,.027),.22,.54);dark=material('Black woven harness',(.022,.027,.032),.53,.1);metal=material('Bright satin silver',(.46,.52,.58),.3,.84);glow=material('Red visual indicators',(.75,.004,.01),.25,.1,3);cyan=material('Cyan visual indicator',(.025,.6,.75),.3,.1,1.2)
def make_mesh(name,points,uvs,polys,mats):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],[q[1] for q in polys]);mesh.update();o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o)
 for m in mats:mesh.materials.append(m)
 layer=mesh.uv_layers.new(name='NativeUV')
 for p,q in zip(mesh.polygons,polys):
  p.use_smooth=True
  for loop,j in zip(p.loop_indices,q[2]):
   if 0<=j<len(uvs):layer.data[loop].uv=uvs[j]
 return o
# keep body topology, excluding internal helper meshes
idx={i:n for n,i in enumerate(ids)};polys=[(g,[idx[i] for i in f],u) for g,f,u in faces if g=='body']
points=[pose(V[i]) for i in ids]
body=make_mesh('Continuous organic body and flexible suit',points,uv,polys,[suit,skin])
color=body.data.color_attributes.new(name='CostumeColor',type='FLOAT_COLOR',domain='POINT')
for j,(i,p) in enumerate(zip(ids,points)):
 x,y,z=p;orig=conv(V[i]);X=abs(x);front=-y
 # red torso, darker central zipper/side flexure and arm inner panels
 c=(.38,.012,.026)
 if z>-.06:c=(.024,.028,.035)
 elif z>-.40 and X<.16:
  k=smooth((X-.085)/.043);c=tuple((1-k)*a+k*b for a,b in zip(c,(.019,.023,.03)))
  if abs(x)<.011:c=(.024,.027,.033)
 elif z>-.4 and X>.16:c=(.15,.008,.018) if front>.018 else (.019,.023,.03)
 if -.57<z<-.40 and X<.18:c=(.026,.029,.036)
 if z<-.89 or (X>.19 and z<-.30):c=(.02,.024,.031)
 if X>.20 and z<-.50:c=(.021,.025,.032)
 color.data[j].color=(*c,1)
for p in body.data.polygons:
 c=sum(points[j].z for j in p.vertices)/len(p.vertices)
 if c>.045:p.material_index=1
su=body.modifiers.new('High detail organic subdivision','SUBSURF');su.levels=1;su.render_levels=2
# MHCLO attachment mapping native UV from source assets; only CC0 files
def attach_asset(rel,name,tex,tint,alpha=True,post=None):
 folder=A/rel; stem=folder/folder.name
 P,U,F=parse(stem.with_suffix('.obj'));lines=stem.with_suffix('.mhclo').read_text().splitlines();sc={}
 for l in lines:
  a=l.split()
  if len(a)==4 and a[0] in ('x_scale','y_scale','z_scale'):
   axis='xyz'.index(a[0][0]);i,j=int(a[1]),int(a[2]);sc[axis]=abs(V[i,axis]-V[j,axis])/float(a[3])
 vals=[];active=False
 for l in lines:
  a=l.split()
  if not a:continue
  if a[0]=='verts':active=True;continue
  if not active:continue
  if a[0].isdigit() and len(a) in (1,9):
   if len(a)==1:p=V[int(a[0])]
   else:p=sum(V[int(a[i])]*float(a[3+i]) for i in range(3))+np.array([float(a[6+i])*sc.get(i,1) for i in range(3)])
   q=conv(p);vals.append(post(q) if post else q)
   if len(vals)==len(P):break
 assert len(vals)==len(P),(name,len(vals),len(P))
 ma=texture(name,tex,tint,.45 if 'hair' not in name.lower() else .56,alpha);o=make_mesh(name,vals,U,F,[ma]);return o
attach_asset('eyes/high-poly','Separate organic eyes',A/'eyes/materials/brown_eye.png',(.9,.93,1),True)
attach_asset('eyebrows/eyebrow001','Independent brows',A/'eyebrows/eyebrow001/eyebrow001.png',(.30,.17,.18))
attach_asset('eyelashes/eyelashes01','Independent lashes',A/'eyelashes/eyelashes01/eyelashes01.png',(.20,.10,.11))
attach_asset('hair/ponytail01','Auburn ponytail hair cards',A/'hair/ponytail01/ponytail01_diffuse.png',(.43,.25,.29),True,lambda q:Vector((q.x,q.y,.12+(q.z-.12)*1.4 if q.z<.12 and q.y>.02 else q.z)))
# independent module mounting: imported GLBs remain editable, source files preserved.
def T(p,sc=(1,1,1),q=None):return Matrix.Translation(Vector(p))@(q.to_matrix().to_4x4() if q else Matrix.Identity(4))@Matrix.Diagonal((*sc,1))
def mount(file,name,mat):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/file));objs=[o for o in s.objects if o not in before];coll=bpy.data.collections.new(name);s.collection.children.link(coll)
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mat@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  coll.objects.link(o)
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
def align(from_,to_,length):
 a=Vector(from_);b=Vector(to_);d=b-a;return T(a,(1,1,d.length/length),Vector((0,0,1)).rotation_difference(d))
for sign,tag in [(1,'R'),(-1,'L')]:
 mount('headset-round-v3.glb',tag+' independent round earcup',T((sign*.068,-.017,.166),(sign*.70,.72,.72)))
 mount('shoulder-reference.glb',tag+' shoulder pauldron',T((sign*.157,.012,-.066),(sign*1.18,1.24,1.10)))
 mount('forearm-reference.glb',tag+' forearm silver shell',align((sign*.269,-.038,-.495),(sign*.213,-.022,-.258),.167))
 mount('knee-reference-v2.glb',tag+' knee guard',T((sign*.084,-.045,-.934),(.90,.95,.90)))
 mount('shin-reference.glb',tag+' shin guard',T((sign*.088,-.033,-1.343),(.95,.99,1.31)))
 mount('boot-reference-v3.glb',tag+' boot',T((sign*.090,.013,-1.42),(1.05,1.00,.89)))
mount('collar-reference.glb','Independent twin-circular collar',T((0,.002,-.055),(1.10,1.10,1.27)))
mount('spine-reference.glb','Independent spine assembly',T((0,.057,-.428),(1.04,1,1.19)))
mount('abdomen-reference.glb','Independent abdominal visual panel',T((0,-.102,-.28),(1.05,1,1)))
# fitted seam/strap/cable decoration, physically on body surface.
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
def ray(x,z,back=False,offset=.004):
 p,n,_,_=tree.ray_cast(Vector((x,1 if back else -1,z)),Vector((0,-1 if back else 1,0)));return p+n*offset if p is not None else None
def tube(name,ps,radius,ma,bezier=True):
 ps=[q for q in ps if q is not None]
 if len(ps)<2:return
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=18;cu.bevel_depth=radius;cu.bevel_resolution=3
 if bezier:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(ps)-1)
  for p,q in zip(sp.bezier_points,ps):p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(ps)-1)
  for p,q in zip(sp.points,ps):p.co=(*q,1)
 o=bpy.data.objects.new(name,cu);s.collection.objects.link(o);cu.materials.append(ma);return o
def box(name,p,size,ma,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.scale=size;o.rotation_euler.y=rot;o.data.materials.append(ma);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new('Rounded fittings','BEVEL');b.width=min(size)*.18;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(name,p,r,depth,ma,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=p);o=bpy.context.object;o.name=name;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();o.data.materials.append(ma);be=o.modifiers.new('Edge fillet','BEVEL');be.width=min(depth*.2,.001);be.segments=3;return o
def strap(name,guide,back,width):
 vs=[];fs=[]
 for a,b in zip(guide,guide[1:]):
  for i in range(12):
   t=i/12;x=a[0]*(1-t)+b[0]*t;z=a[1]*(1-t)+b[1]*t;row=[ray(x+width*h,z,back,.006) for h in [-.5,-.25,0,.25,.5]]
   if any(p is None for p in row):continue
   n=len(vs);vs+=row
   if n:
    for j in range(4):fs.append([n-5+j,n-4+j,n+j+1,n+j])
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);mesh.materials.append(dark)
 for p in mesh.polygons:p.use_smooth=True
 mo=o.modifiers.new('Leather thickness','SOLIDIFY');mo.thickness=.003;be=o.modifiers.new('Rounded edges','BEVEL');be.width=.001;be.segments=3
for sign,tag in [(1,'R'),(-1,'L')]:
 guide=[(sign*x,z) for x,z in [(.082,-.018),(.115,-.073),(.108,-.14),(.102,-.22),(.105,-.31),(.123,-.421)]]
 strap(tag+' fitted front harness',guide,False,.023);strap(tag+' fitted rear harness',guide,True,.024)
 for x,z in guide[1:-1]:
  p=ray(x,z,False,.015);box(tag+' silver chest clasp',p,(.023,.010,.019),metal,sign*.13)
 tube(tag+' silver chest contour',[ray(sign*x,z,False,.007) for x,z in [(.021,-.052),(.07,-.08),(.085,-.14),(.059,-.20),(.018,-.205)]],.0017,metal)
 tube(tag+' flexible chest cable',[ray(sign*x,z,False,.019) for x,z in [(.104,-.069),(.138,-.12),(.137,-.18),(.10,-.23),(.071,-.29)]],.0022,metal)
 # body sides and hip attachments
 for j,(x,z) in enumerate([(.061,-.432),(.098,-.435),(.133,-.438)]):
  p=ray(sign*x,z,False,.023)
  if p:box(tag+' belt individual pouch',p,(.035,.023,.044),dark,sign*.12);box(tag+' pouch metal face',p+Vector((0,-.012,0)),(.026,.009,.021),metal);disk(tag+' pouch red LED',p+Vector((-.006,-.019,0)),.0027,.003,glow)
 for j,z in enumerate([-.57,-.64]):
  tube(tag+' thigh conformal decorative band '+str(j),[ray(sign*x,z,False,.010) for x in [.051,.073,.106,.138]],.006,dark)
# front full belt and buckle + zipper track
for back in (False,True):
 tube('Waist belt '+('back' if back else 'front'),[ray(x,-.427,back,.012) for x in np.linspace(-.143,.143,24)],.012,dark)
p=ray(0,-.427,False,.023);box('Silver waist clasp',p,(.049,.015,.033),metal)
for i in range(103):
 z=-.065-i*.0025;p=ray(0,z,False,.005)
 if p:box('Individual zipper tooth',p,(.009,.004,.0014),metal)
# head band and crown decorative components
tube('Curved headband',[(.071,-.014,.17),(.090,-.009,.238),(.066,.006,.284),(0,.012,.300),(-.066,.006,.284),(-.090,-.009,.238),(-.071,-.014,.17)],.006,dark)
for sign in [-1,1]:
 for a in [.48,.85,1.12]:
  p=Vector((sign*.096*math.cos(a),-.018,.196+.105*math.sin(a)));box('Crown independent silver mounting plate',p,(.022,.012,.016),metal,sign*(a-math.pi/2));disk('Crown small red indicator',p+Vector((0,-.01,0)),.0033,.003,glow)
# forehead cyan status dot, fine skin-following lead
p=ray(.010,.219,False,.004)
if p:disk('Forehead marker',p,.0068,.0026,metal);disk('Forehead cyan core',p+Vector((0,-.002,0)),.005,.002,cyan)
tube('Forehead fine lead',[ray(x,z,False,.003) for x,z in [(.012,.219),(-.004,.226),(-.024,.224),(-.046,.207)]],.0007,dark)
tube('Cheek cyan mark',[ray(.058,z,False,.0025) for z in [.144,.150,.156,.161]],.001,cyan)
for name,pts in [
 ('upper crown arc',[(-.133,-.033,.205),(-.20,.037,.256),(-.157,.122,.32),(0,.145,.35),(.17,.14,.30),(.216,.03,.257),(.135,-.032,.204)]),
 ('middle loop',[(-.133,-.044,.183),(-.22,-.01,.146),(-.25,.043,.078),(-.23,.096,-.009),(-.10,.141,-.069),(.12,.123,-.048),(.254,.045,.055),(.136,-.046,.18)]),
 ('rear loop',[(.135,-.053,.204),(.24,.007,.216),(.26,.061,.15),(.229,.113,.081),(.076,.161,.009),(-.098,.172,.003),(-.211,.114,.075),(-.135,-.036,.19)]),
 ('lower sweep',[(-.132,-.039,.161),(-.214,.015,.096),(-.244,.065,.007),(-.196,.105,-.11),(-.036,.126,-.148),(.153,.087,-.109),(.25,.020,-.01),(.134,-.042,.160)])]:
 tube(name,pts,.00175,red)
# genuine individual fine auburn strands on top of CC0 hair card geometry
random.seed(85)
hairmat=[material('Auburn fiber '+str(i),c,.43) for i,c in enumerate([(.028,.007,.012),(.053,.013,.024),(.08,.021,.035),(.034,.009,.015)])]
def strandgroup(name,n,fn,depth=.000073):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=depth;cu.bevel_resolution=1
 for m in hairmat:cu.materials.append(m)
 for i in range(n):
  ps=fn(i);sp=cu.splines.new('POLY');sp.points.add(len(ps)-1);sp.material_index=random.randrange(len(hairmat))
  for j,(q,p) in enumerate(zip(ps,sp.points)):p.co=(*q,1);p.radius=max(.10,(1-j/(len(ps)-1))**.3)
 o=bpy.data.objects.new(name,cu);s.collection.objects.link(o)
for k in range(9):
 def tail(i,k=k):
  center=(k-4)*.007;phase=k*1.04+random.uniform(-.23,.23);rx=random.uniform(-.005,.005);ry=random.uniform(-.005,.005);length=random.uniform(.39,.45);amp=random.uniform(.009,.016)
  return [( (center+rx)*(.25+.75*math.sin(math.pi*j/55)) + amp*math.sin(2*math.pi*1.5*j/55+phase)*math.sin(math.pi*j/55),
  .035+.095*math.sin(math.pi*.82*j/55)+ry+(.006*math.sin(2*math.pi*2*j/55+phase))*math.sin(math.pi*j/55), .265-length*j/55) for j in range(56)]
 strandgroup('Separate wavy hair lock '+str(k),290,tail)
def sweep(i):
 d=random.uniform(-.006,.006);phase=random.uniform(0,.2);return [(.027-.096*math.sin(.9*math.pi*j/36*.60)+d,-.063-.052*math.sin(math.pi*j/36*.87),.281-.13*(j/36)**1.25) for j in range(37)]
strandgroup('Swept front auburn fibers',1550,sweep,.000068)
# actual render lighting and camera 
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,power,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=p;aim(o,(0,0,-.45))
light('Large soft key',(-2.1,-3,2.8),220,(1,.91,.84),3);light('Cool fill',(2.3,-2,1.7),150,(.77,.87,1),2.7);light('Back rim',(0,2.6,1.4),190,(1,.40,.42),2)
world=bpy.data.worlds.new('Studio backdrop');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.030,.037,.046,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.45;s.world=world
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-1.424));floor=bpy.context.object;floor.name='Studio floor';floor.data.materials.append(material('Charcoal studio floor',(.022,.028,.035),.72))
cam=bpy.data.objects.new('Orthographic character camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);cam.location=(0,-3.7,-.54);aim(cam,(0,0,-.54));cam.data.type='ORTHO';cam.data.ortho_scale=2.02;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.resolution_x=1100;s.render.resolution_y=1600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
bpy.data.orphans_purge(do_recursive=True)
for im in bpy.data.images:
 if im.source=='FILE':assert im.packed_file;im.filepath='//textures/'+im.name
s.render.filepath='//recovered-front.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v1.blend'),compress=True)
s.render.filepath=str(R/'recovered-front.png');bpy.ops.render.render(write_still=True)
for name,loc,target in [('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.08,-.90,.20),(0,-.03,.13))]:
 cam.location=loc;aim(cam,target)
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.07,.17))).length;cam.data.dof.aperture_fstop=6.3;s.render.resolution_x=1100;s.render.resolution_y=1300
 s.cycles.samples=36;s.render.filepath=str(R/('recovered-'+name+'.png'));bpy.ops.render.render(write_still=True)
