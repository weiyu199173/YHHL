import bpy,math,random,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v2.blend'));s=bpy.context.scene;cam=s.camera
body=s.objects.get('Continuous organic body and flexible suit')
# Pixel positions on orthographic front camera map into world x/z; reference alignment is in projected coordinates.
curr=np.load(R/'render-landmarks.npy')[:,:2];target=np.load(R/'face-target-pixels.npy')
W,H=1100,1600;ps=cam.data.ortho_scale/H
print('Pixel scale',ps,'camera',cam.location[:],cam.data.ortho_scale)
def plane(p):return Vector(((p[0]-W/2)*ps,0,-.54+(H/2-p[1])*ps))
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
C=[];D=[]
for a,b in zip(curr,target):
 p=plane(a);q=plane(b);hit,n,k,di=tree.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)))
 if hit is None or hit.y>-.012 or hit.z<.015:continue
 d=np.array([q.x-p.x,q.z-p.z]);length=np.linalg.norm(d)
 if length>.007:d*=.007/length
 C.append([hit.x,hit.z]);D.append(d)
C=np.array(C);D=np.array(D);assert len(C)>300
# Smooth Gaussian weighted local deformation of actual facial vertices. The back of the skull is anchored.
def deform(p):
 q=np.array([p.x,p.z]);d2=((C-q)**2).sum(1);ii=np.argpartition(d2,12)[:12];w=np.exp(-d2[ii]/(.010**2));den=w.sum()
 if den<.001:return np.zeros(2)
 influence=min(1,max(0,(-p.y+.01)/.055));influence*=min(1,max(0,(p.z-.035)/.045))
 return (w[:,None]*D[ii]).sum(0)/den*.83*influence
lengths=[]
for v in body.data.vertices:
 p=v.co
 if p.z>.035 and abs(p.x)<.10 and p.y<.006:
  d=deform(p);v.co.x+=d[0];v.co.z+=d[1];lengths.append(np.linalg.norm(d))
for o in s.objects:
 if o.name in ('Separate organic eyes','Independent brows','Independent lashes'):
  for v in o.data.vertices:
   d=deform(v.co);v.co.x+=d[0];v.co.z+=d[1]
print('Face fit',len(C),'control hits',len(lengths),'vertices mean mm',np.mean(lengths)*1000,'max',np.max(lengths)*1000)
# Reference-inspired makeup masks are original procedural colours, not raw photograph pixels.
# Convert target pixel landmarks to x,z, and match mouth and eye regions.
t=np.array([[plane(i).x,plane(i).z] for i in target])
attr=body.data.color_attributes.new(name='MakeupMasksV3',type='FLOAT_COLOR',domain='POINT')
lipcenter=(t[13]+t[14])/2; lipwidth=abs(t[291,0]-t[61,0])/2
eyeL=(t[33]+t[133])/2;eyeR=(t[263]+t[362])/2
for v in body.data.vertices:
 x,y,z=v.co;front=min(1,max(0,(-y-.025)/.05))
 # Soft cheek warm/cool separation, quiet dark eyeshadow, deep natural berry lips.
 blush=.47*math.exp(-((abs(x)-.040)/.021)**2-((z-(lipcenter[1]+.023))/.023)**2)*front
 # Lip boundary follows reference fitted landmark width and upper/lower shape, not an arbitrary painted rectangle.
 w=max(0,1-((x-lipcenter[0])/max(.008,lipwidth))**2)**.6
 hi=lipcenter[1]+.0045*w;lo=lipcenter[1]-.0055*w
 lip=min(1,max(0,min((z-lo)/.0014,(hi-z)/.0014)))*front*.71 if w>0 else 0
 e=eyeL if x<0 else eyeR
 shadow=.62*math.exp(-((x-e[0])/.018)**4-((z-(e[1]+.003))/.008)**2)*front
 attr.data[v.index].color=(blush,lip,shadow,1)
skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes.get('Principled BSDF')
source=b.inputs['Base Color'].links[0].from_socket
vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=attr.name;sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],sep.inputs['Color'])
for sock,c in [('Red',(.48,.12,.16,1)),('Green',(.245,.045,.057,1)),('Blue',(.14,.065,.08,1))]:
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';nt.links.new(sep.outputs[sock],mix.inputs[0]);nt.links.new(source,mix.inputs[1]);mix.inputs[2].default_value=c;source=mix.outputs[0]
nt.links.new(source,b.inputs['Base Color'])
b.inputs['Subsurface Weight'].default_value=.085
coord=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1400;noise.inputs['Detail'].default_value=2;nt.links.new(coord.outputs['Object'],noise.inputs['Vector']);bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.00018;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.41;rough.inputs['To Max'].default_value=.60;nt.links.new(noise.outputs['Fac'],rough.inputs['Value']);nt.links.new(rough.outputs['Result'],b.inputs['Roughness'])
# Fix forehead hair silhouette: preserve CC0 card underneath, add real irregular curved hair locks and wavy ponytail.
random.seed(733)
for o in list(s.objects):
 if o.name.startswith('Swept front auburn fibers'):bpy.data.objects.remove(o,do_unlink=True)
col=bpy.data.collections.new('V3 independent finer hair and headgear');s.collection.children.link(col)
def mat(n,c,r=.4,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
fiber=[mat('V3 wine-black hair fiber '+str(i),c,.43) for i,c in enumerate([(.021,.005,.010),(.038,.009,.017),(.067,.016,.028),(.09,.025,.045),(.028,.008,.016)])]
def group(n,count,fn,dep):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=dep;cu.bevel_resolution=1
 for m in fiber:cu.materials.append(m)
 for i in range(count):
  pts=fn(i);sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(fiber))
  for j,(pt,q) in enumerate(zip(sp.points,pts)):pt.co=(*q,1);pt.radius=max(.07,(1-j/(len(pts)-1))**.3)
 o=bpy.data.objects.new(n,cu);col.objects.link(o)
# Swept up hair with a side wave, no large rigid wedge. Multiple overlapping independently editable fine locks.
guides=[
[(.030,-.058,.274),(.016,-.083,.285),(-.012,-.107,.274),(-.047,-.111,.241),(-.060,-.099,.208),(-.057,-.086,.174)],
[(.020,-.048,.280),(-.013,-.072,.287),(-.040,-.100,.266),(-.062,-.103,.232),(-.074,-.088,.20),(-.066,-.077,.168)],
[(.029,-.053,.279),(.049,-.075,.270),(.065,-.079,.242),(.069,-.064,.211),(.059,-.057,.175)],
[(-.012,-.085,.265),(-.035,-.112,.250),(-.048,-.120,.219),(-.054,-.102,.190),(-.063,-.092,.162),(-.050,-.080,.127)]
]
def cat(p0,p1,p2,p3,t):return .5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
for k,guide in enumerate(guides):
 def fn(i,guide=guide,k=k):
  spread=.006 if k<3 else .004;d=Vector((random.uniform(-spread,spread),random.uniform(-spread*.65,spread*.65),random.uniform(-spread*.40,spread*.40)))
  ps=[Vector(p)+d*(.25+.75*math.sin(math.pi*j/(len(guide)-1))) for j,p in enumerate(guide)];a=[]
  for j in range(len(ps)-1):
   for u in range(7):a.append(cat(ps[max(0,j-1)],ps[j],ps[j+1],ps[min(len(ps)-1,j+2)],u/7))
  a.append(ps[-1]);return a
 group('Individual swept crown lock '+str(k),950 if k<3 else 410,fn,.000058)
# Rear crown strands on scalp cards, plus different phases and long curls.
for sign in [-1,1]:
 def fn(i,sign=sign):
  u=random.random();x=sign*(.061*(1-.24*u)+random.uniform(-.004,.004));z=.165+.098*u;y=.033+.02*u
  return [(x*(1-j/33)+sign*.009*j/33, y*(1-j/33)+.051*j/33+.036*math.sin(math.pi*j/33),z*(1-j/33)+.271*j/33) for j in range(34)]
 group(('L' if sign<0 else 'R')+' swept rear crown fine fibers',700,fn,.000058)
# Metal layers on crown and silver frontal sheath ornament.
silver=mat('Headgear satin bright silver',(.55,.59,.63),.27,.86);black=mat('Headgear graphite detail',(.027,.035,.044),.32,.64);red=mat('Headgear burgundy display shell',(.41,.009,.021),.24,.52);glow=mat('Headgear bright red tiny status',(.85,.004,.007),.25,.08,3)
def put(o,name,ma):
 o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(ma);return o
def box(n,p,size,ma,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,ma);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Machined fillet','BEVEL');be.width=min(size)*.19;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,ma,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=put(bpy.context.object,n,ma);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Rim','BEVEL');be.width=min(d*.2,.001);be.segments=3;return o
def curve(n,p,r,ma):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(p)-1)
 for q,v in zip(p,sp.bezier_points):v.co=q;v.handle_left_type=v.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
for sign in [-1,1]:
 for i,a in enumerate([.38,.71,1.05]):
  x=sign*.094*math.cos(a);z=.196+.105*math.sin(a);p=Vector((x,-.014,z))
  box('Crown layered dark trim',p+Vector((0,.002,.004)),(.025,.025,.016),black,sign*(a-math.pi/2))
  box('Floating silver decorative headgear tab',p+Vector((sign*.008,.007,.012)),(.008,.028,.022),silver,sign*(a-math.pi/2))
  disk('Crown rivet bright',p+Vector((.008,-.015,.002)),.0021,.002,silver)
  disk('Crown red socket',p+Vector((-.006,-.016,.004)),.0026,.003,glow)
 curve('Fine crown red cable',[(sign*.133,-.035,.173),(sign*.108,-.035,.233),(sign*.081,-.035,.275),(sign*.037,-.012,.306)],.001,red)
# left temple design ornament, kept small and separate
p=Vector((-.064,-.091,.215));box('Asymmetric left temple frame',p,(.022,.014,.025),black,-.22)
box('Asymmetric left temple polished insert',p+Vector((0,-.008,0)),(.016,.003,.018),silver,-.22)
for i in range(3):disk('Temple delicate screw',p+Vector((.006,-.012,-.006+.006*i)),.0015,.002,black)
# Save reusable clean packed source before rendering.
s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v3-front.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v3.blend'),compress=True)
(R/'face-fit-v3.json').write_text(json.dumps({'control_hits':len(C),'vertices':len(lengths),'mean_delta_mm':float(np.mean(lengths)*1000),'max_delta_mm':float(np.max(lengths)*1000),'status':'reference-aligned image-space adjustment, not final likeness'},indent=2))
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('portrait',(.05,-.86,.16),(0,-.032,.13)),('back',(0,3.7,-.54),(0,0,-.54))]:
 cam=s.camera;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=75;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.070,.157))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1150;s.render.resolution_y=1400
 elif name=='back':
  cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.resolution_x=1100;s.render.resolution_y=1600
 s.render.filepath=str(R/('v3-'+name+'.png'));bpy.ops.render.render(write_still=True)
