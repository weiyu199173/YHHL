import bpy,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v1.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
# Fit the silhouette with local vertex changes, leave topology and native UV untouched.
for v in body.data.vertices:
 x,y,z=v.co;h=math.exp(-((z+.59)/.19)**4)
 if abs(x)<.23 and z<-.39:
  v.co.x=x*(1-.10*h)
  if y>0:v.co.y=y*(1-.16*h)
 # decrease exaggerated fingers spread; the hand remains articulated mesh
 if abs(x)>.195 and z<-.52 and z>-.80:
  w=smooth((-z-.51)/.14);v.co.y=-.04+(y+.04)*(1-.27*w)
# Keep complete anatomy in an independent hidden source object, then mask organic feet under boot.
base=body.copy();base.data=body.data.copy();base.name='Hidden anatomical source for future rigging';s.collection.objects.link(base);base.hide_render=True;base.hide_viewport=True
vg=body.vertex_groups.new(name='Visible outside boots')
vg.add([v.index for v in body.data.vertices if v.co.z>=-1.30],1,'REPLACE')
mod=body.modifiers.new('Non-destructive foot shell clipping prevention','MASK');mod.vertex_group=vg.name
# Mask after subsurf would interpolate weights; the whole foot remains present in source.
for o in list(s.objects):
 if o.name.startswith(('Waist belt ','Silver waist clasp','R thigh conformal','L thigh conformal','R silver chest contour','L silver chest contour','R flexible chest cable','L flexible chest cable')):bpy.data.objects.remove(o,do_unlink=True);continue
 if o.name.startswith('Independent twin-circular collar | '):o.location.z+=.018
 # enlarge earpieces in vertical dimension around realistic cup center, preserve round shape.
 if 'independent round earcup |' in o.name:
  from mathutils import Matrix
  o.matrix_world=Matrix.Translation(Vector((0,0,.166)))@Matrix.Diagonal((1,1,1.15,1))@Matrix.Translation(Vector((0,0,-.166)))@o.matrix_world
 # Avoid zipper clipping through the separate abdomen module.
 if o.name.startswith('Individual zipper tooth') and -.344<o.location.z<-.222:bpy.data.objects.remove(o,do_unlink=True)
# re-evaluate continuous anatomy for fresh fitted surfaces
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
def ray(x,z,back=False,offset=.005):
 p,n,i,d=tree.ray_cast(Vector((x,1 if back else -1,z)),Vector((0,-1 if back else 1,0)));return p+n*offset if p is not None else None
def mat(n,c,rough=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
dark=mat('Matte dark webbing',(.018,.023,.029),.6,.12);steel=mat('Brushed bright silver fittings',(.55,.6,.65),.29,.84);red=mat('Rich scarlet articulated shell',(.52,.015,.026),.25,.58);blackmetal=mat('Dark anodized outlines',(.044,.053,.065),.34,.68);glow=mat('Decorative crimson light',(.9,.003,.009),.24,.1,3)
col=bpy.data.collections.new('V2 fitted costume details');s.collection.children.link(col)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def tube(n,p,r,ma,bez=False):
 p=[q for q in p if q is not None]
 if len(p)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=r;cu.bevel_resolution=3
 if bez:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(p)-1)
  for q,v in zip(p,sp.bezier_points):v.co=q;v.handle_left_type=v.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(p)-1)
  for q,v in zip(p,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
def box(n,p,sz,ma,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,ma);o.scale=sz;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Soft corner','BEVEL');be.width=min(sz)*.2;be.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,ma,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=put(bpy.context.object,n,ma);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Rim rounding','BEVEL');be.width=min(d*.24,.001);be.segments=3;return o
# actual continuous full circumference belts for waist and each thigh, built by radial surfaces, with inclination.
def wrap(n,cx,cy,zc,width,slope,off=.006):
 V=[];F=[];N=96
 for j in range(3):
  for i in range(N):
   a=2*math.pi*i/N;z=zc+(j/2-.5)*width+slope*math.cos(a);d=Vector((math.cos(a),math.sin(a),0));p,nor,k,dist=tree.ray_cast(Vector((cx,cy,z)),d)
   if p is None:raise RuntimeError('wrap missing '+n)
   V.append(p+d*off)
 for j in range(2):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;F.append([a,b,b+N,a+N])
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(dark)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Woven band real thickness','SOLIDIFY');so.thickness=.004;so.offset=0;be=o.modifiers.new('Rounded band edge','BEVEL');be.width=.0011;be.segments=3
 return o
wrap('Complete fitted waist belt',0,0,-.428,.039,0,.009)
for sign,tag in [(1,'R'),(-1,'L')]:
 for j,(z,w,slope) in enumerate([(-.591,.021,sign*.019),(-.681,.016,sign*.022)]):
  wrap(tag+' fitted thigh band '+str(j),sign*.092,-.012,z,w,slope,.006)
  p=ray(sign*.125,z,False,.013);box(tag+' thigh band clasp '+str(j),p,(.025,.013,.028),blackmetal,sign*.12)
 for j,z in enumerate([-.542,-.62,-.698]):
  p,nor,k,d=tree.ray_cast(Vector((sign*.09,-.012,z)),Vector((sign,0,0)))
  if p:
   box(tag+' side thigh segmented housing '+str(j),p+Vector((sign*.01,0,0)),(.021,.047,.043),blackmetal)
   box(tag+' scarlet thigh inlay '+str(j),p+Vector((sign*.022,0,0)),(.010,.036,.032),red)
   disk(tag+' lateral round screw '+str(j),p+Vector((sign*.030,0,0)),.005,.003,steel,(sign,0,0))
 # continuous chest and leg seams with dense ray samples, no smooth curve clipping
 for i,guide in enumerate([
  [(.020,-.071),(.049,-.082),(.081,-.125),(.080,-.167),(.056,-.20),(.021,-.207)],
  [(.021,-.211),(.057,-.222),(.076,-.267),(.092,-.320),(.103,-.388)],
  [(.046,-.481),(.080,-.493),(.128,-.524),(.155,-.568)],
  [(.065,-.697),(.059,-.749),(.065,-.81),(.076,-.885)]
 ]):
  pts=[]
  for a,b in zip(guide,guide[1:]):
   for k in range(12):
    t=k/12;pts.append(ray(sign*(a[0]*(1-t)+b[0]*t),a[1]*(1-t)+b[1]*t,False,.007))
  tube(tag+' real conformal raised seam '+str(i),pts,.0015,steel if i<3 else blackmetal)
 for j,guide in enumerate([[(.095,-.075),(.138,-.10),(.142,-.17),(.108,-.24),(.08,-.29)],[(.109,-.10),(.15,-.16),(.136,-.21),(.105,-.26)]]):
  pts=[]
  for a,b in zip(guide,guide[1:]):
   for k in range(12):
    t=k/12;pts.append(ray(sign*(a[0]*(1-t)+b[0]*t),a[1]*(1-t)+b[1]*t,False,.017))
  tube(tag+' fitted curved silver cable '+str(j),pts,.0021,steel if j==0 else blackmetal)
 # rear segmented ribbon, real sockets and fasteners
 for j,z in enumerate(np.linspace(-.105,-.36,8)):
  p=ray(sign*(.098+.018*math.sin(j*.5)),float(z),True,.014)
  if p:
   box(tag+' rear harness raised rib '+str(j),p,(.030,.012,.014),blackmetal,sign*.07)
   if j%2==0:disk(tag+' rear rib silver fastener',p+Vector((0,.007,0)),.003,.002,steel,(0,1,0))
 # hands: small red glove back shell pieces against the exterior surface. Side ray stays on existing glove.
 for j,z in enumerate([-.523,-.55,-.58,-.606]):
  p,nor,k,d=tree.ray_cast(Vector((sign*.65,-.043,z)),Vector((-sign,0,0)))
  if p is not None and abs(p.x)>.22:
   o=box(tag+' articulated red glove back '+str(j),p+Vector((sign*.005,0,0)),(.010,.036,.020),red)
   box(tag+' separate glove knuckle trim '+str(j),p+Vector((sign*.012,0,0)),(.005,.023,.009),blackmetal)
 # crown loop ends connect to physical earcup through short decorative red guides.
 for z,y,x in [(.205,-.033,.133),(.183,-.044,.133),(.161,-.039,.132)]:
  tube(tag+' cable attachment sleeve',[(sign*x,y,z),(sign*.119,-.028,z-.008),(sign*.106,-.024,.177)],.0018,red,True)
p=ray(0,-.428,False,.025);box('Central belt steel clasp',p,(.053,.016,.032),steel)
p2=ray(0,-.472,False,.023)
if p2:
 disk('Lower central belt medallion',p2,.024,.013,blackmetal)
 disk('Lower spiral bezel',p2+Vector((0,-.008,0)),.018,.004,steel)
 pts=[p2+Vector(((.002+.00011*i)*math.cos(i*.15),-.012,(.002+.00011*i)*math.sin(i*.15))) for i in range(110)]
 tube('Lower belt embossed spiral',pts,.0014,red)
# Knee panel color from independent original, steel grey rather than black.
for o in s.objects:
 if o.type=='MESH' and 'knee guard |' in o.name and any(k in o.name for k in ['face','plate']):
  for m in o.data.materials:
   if m and m.use_nodes:
    b=m.node_tree.nodes.get('Principled BSDF')
    if b:b.inputs['Base Color'].default_value=(.35,.39,.43,1);b.inputs['Metallic'].default_value=.7;b.inputs['Roughness'].default_value=.31
# Improve lighting contrast, make ground visibly physical, avoid dim diffuse face.
for o in s.objects:
 if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=1.2
s.cycles.use_denoising=False;s.cycles.samples=48;s.render.filepath='//v2-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v2.blend'),compress=True)
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54))]:
 cam=s.camera;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(R/('v2-'+name+'.png'));bpy.ops.render.render(write_still=True)
