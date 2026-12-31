import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v11.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit');hair=s.objects.get('Auburn ponytail hair cards')
col=bpy.data.collections.new('V12 individual rounded head cable sweeps and fine decorative styling');s.collection.children.link(col)
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
red=mat('V12 deep crimson decorative flexible cable',(.47,.010,.023),.27,.12,.22)
darkred=mat('V12 dark scarlet micro cable',(.28,.008,.017),.38,.15)
silver=mat('V12 satin silver detailed brackets',(.55,.61,.67),.29,.87)
black=mat('V12 dark graphite ornamental carrier',(.020,.027,.035),.38,.65)
glow=mat('V12 red status jewel',(.9,.003,.010),.23,.1,3.5)
leather=mat('V12 flexible neck mat',(.026,.031,.039),.52,.10)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,m,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Tiny beveled edge','BEVEL');be.width=min(size)*.19;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine rim edge','BEVEL');be.width=min(d*.22,.0009);be.segments=3;return o
def tube(n,pts,r,m,bezier=False,cyclic=False):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;cu.resolution_u=32
 if bezier:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
  for q,p in zip(sp.bezier_points,pts):q.co=p;q.handle_left_type=q.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  for q,p in zip(sp.points,pts):q.co=(*p,1)
 sp.use_cyclic_u=cyclic;o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def torus(n,p,r,minor,ma):
 bpy.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=12,location=p,major_radius=r,minor_radius=minor,rotation=(math.pi/2,0,0));return put(bpy.context.object,n,ma)
# Replace planar/pinched side-profile cable paths with independently anchored smooth, three-dimensional sweeps.
# Keep the former geometry hidden and editable for comparison; endpoints remain at real round headset cover fixtures.
for o in list(s.objects):
 if o.name in ('upper crown arc','middle loop','rear loop','lower sweep') or 'cable attachment sleeve' in o.name:o.hide_render=True;o.hide_viewport=True
# Each sweep has a distinct non-planar depth curve, using gently varying positions around (not through) the head and tail.
sweeps=[
 ('High elegant upper loop',[(.125,-.026,.188),(.174,-.019,.232),(.179,.031,.279),(.122,.091,.307),(.022,.151,.315),(-.108,.170,.282),(-.176,.112,.234),(-.186,.031,.194),(-.127,-.027,.177)],.00130,red),
 ('Wide diagonal rear loop',[(.132,-.026,.174),(.195,.018,.210),(.225,.080,.180),(.178,.158,.117),(.065,.208,.071),(-.082,.205,.074),(-.197,.137,.110),(-.216,.033,.146),(-.130,-.027,.181)],.00165,red),
 ('Lower loose diagonal sweep',[(-.128,-.032,.163),(-.199,.023,.128),(-.221,.084,.048),(-.160,.156,-.031),(-.035,.188,-.078),(.111,.163,-.053),(.216,.092,.011),(.201,.019,.086),(.128,-.024,.166)],.00175,red),
 ('Opposite deep wrap',[(.127,-.035,.165),(.190,.023,.136),(.214,.089,.073),(.144,.158,.015),(.027,.181,-.022),(-.112,.158,.021),(-.203,.088,.095),(-.205,.026,.17),(-.128,-.029,.185)],.00150,red),
 ('Slender irregular upper crown accent',[(-.103,.006,.245),(-.143,.055,.289),(-.062,.110,.314),(.048,.136,.307),(.128,.095,.274),(.115,.025,.242)],.00095,darkred)
]
for n,p,r,m in sweeps:tube(n,p,r,m,True)
# real visual fittings and strain-relief cuffs at each end, tiny independent cylinders/rings.
for n,points,r,m in sweeps[:4]:
 for i in (0,-1):
  p=Vector(points[i]);q=Vector(points[1] if i==0 else points[-2]);d=(q-p).normalized()
  disk(n+' end grommet',p,.0038,.007,black,d)
  disk(n+' polished small connection collar',p+d*.004,.0030,.003,silver,d)
# Refine crown into smaller and layered asymmetric decorative silver brackets, removable independent visual parts.
for o in s.objects:
 if o.type=='MESH' and any(k in o.name for k in ['Floating silver decorative headgear tab','slender raised crown accent','Crown independent silver mounting plate','Crown layered dark trim']):
  o.scale*=.83
for sign,tag in [(1,'R'),(-1,'L')]:
 for j,a in enumerate([.47,.81,1.12]):
  p=Vector((sign*.092*math.cos(a),-.004,.199+.102*math.sin(a)))
  box(tag+' crown fine dark inset visual rail '+str(j),p+Vector((0,-.020,.004)),(.019,.008,.006),black,sign*(a-math.pi/2))
  box(tag+' tiny silver crown edge '+str(j),p+Vector((sign*.005,-.022,.009)),(.010,.006,.005),silver,sign*(a-math.pi/2))
  disk(tag+' tiny red status point ',p+Vector((sign*.004,-.026,.004)),.0020,.0025,glow)
  for dx in [-.004,.004]:disk(tag+' crown fastener micro detail',p+Vector((dx,-.025,-.003)),.0013,.002,silver)
 # Curved wire across crown assembly close to skull band, smaller than free loops.
 tube(tag+' narrow red headband wire',[(sign*.102,-.025,.183),(sign*.105,.004,.218),(sign*.087,.016,.261),(sign*.048,.007,.29),(sign*.013,.003,.299)],.00095,darkred,True)
# Layered front neck ornament visible at collar. Measure existing front plate rather than assume a flat position.
for o in s.objects:
 if o.type=='MESH' and 'Independent twin-circular collar | center_panel' in o.name:
  from mathutils import Vector
  v=[o.matrix_world@Vector(q) for q in o.bound_box]
  y=min(p.y for p in v)-.002;z0=min(p.z for p in v);z1=max(p.z for p in v)
  for i,z in enumerate(np.linspace(z0+.009,z1-.009,3)):
   p=Vector((0,y,float(z)));torus('Collar fine concentric brushed ornament '+str(i),p,.0051,.0010,silver)
   torus('Collar dark inner concentric ornament '+str(i),p+Vector((0,-.0014,0)),.0034,.0007,black)
   disk('Collar small dark center '+str(i),p+Vector((0,-.002,0)),.0022,.002,leather)
  break
# Real natural side-head hair paths on the actual visible card surface, covering remaining smooth scalp shine.
dg=bpy.context.evaluated_depsgraph_get();ev=hair.evaluated_get(dg);me=ev.to_mesh();ht=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(q.vertices) for q in me.polygons]);ev.to_mesh_clear()
random.seed(327)
mats=[m for m in bpy.data.materials if m.name.startswith('V7 dark wine hair filament')];count=0
for sign,tag in [(1,'R'),(-1,'L')]:
 for k in range(7):
  cu=bpy.data.curves.new(tag+' side scalp individual fibers '+str(k),'CURVE');cu.dimensions='3D';cu.bevel_depth=.000035;cu.bevel_resolution=1
  for m in mats:cu.materials.append(m)
  for i in range(230):
   shift=random.uniform(-.004,.004);w=random.uniform(.0013,.0035);pts=[]
   for j in range(43):
    t=j/42;y=-.063+.170*t;z=.199+.0095*k+(.047-.004*k)*t+.012*math.sin(math.pi*t)+shift*math.sin(math.pi*t)
    p,n,q,d=ht.ray_cast(Vector((sign*.55,y,z)),Vector((-sign,0,0)))
    if p is not None and sign*p.x>.035 and p.z>.162:pts.append(p+Vector((sign*w,0,0)))
   if len(pts)<16:continue
   sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(mats))
   for j,(p,v) in enumerate(zip(pts,sp.points)):v.co=(*p,1);v.radius=max(.07,1-j/(len(pts)-1))
   count+=1
  o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# lighten V11 dark lipstick from theatrical near-black to original muted wine red.
attr=body.data.color_attributes.get('MakeupMasksV11')
for v in attr.data:
 r,g,b,a=v.color;v.color=(r*.96,g*.79,b*.90,a)
nt=body.data.materials[1].node_tree
for n in nt.nodes:
 if n.type=='MIX_RGB' and n.inputs[0].is_linked and n.inputs[0].links[0].from_socket.name=='Green':n.inputs[2].default_value=(.27,.060,.072,1)
# A few subtle decorative microstitch traces on scarlet front chest, original geometry not texture projection.
bodyev=body.evaluated_get(dg);me=bodyev.to_mesh();bt=BVHTree.FromPolygons([bodyev.matrix_world@p.co for p in me.vertices],[tuple(p.vertices) for p in me.polygons]);bodyev.to_mesh_clear()
def front(x,z,off=.004):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p+n*off if p is not None else None
for sign,tag in [(1,'R'),(-1,'L')]:
 for i,g in enumerate([[(.032,-.087),(.045,-.073),(.061,-.082)],[(.043,-.106),(.056,-.097),(.063,-.108)],[(.067,-.118),(.078,-.112),(.086,-.125)]]):
  p=[]
  for a,b in zip(g,g[1:]):
   for j in range(10):
    t=j/10;p.append(front(sign*(a[0]*(1-t)+b[0]*t),a[1]*(1-t)+b[1]*t,.0035))
  tube(tag+' fine upper chest original decorative stitch '+str(i),p,.00055,silver)
# clean packed model checkpoint before real high-sample renders.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=80;s.render.resolution_x=1100;s.render.resolution_y=1600;s.render.filepath='//v12-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v12.blend'),compress=True)
(R/'crown-study-v12.json').write_text(json.dumps({'red_cable_paths_replaced':len(sweeps),'additional_sc​​alp_surface_fibers'.replace('\u200b',''):count,'new_collection_objects':len(col.objects),'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=80
  # actual cinematic key and soft fill for close, original studio remains saved in model.
  for o in s.objects:
   if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.86;o.location.x-=.45
   if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.70
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v12-'+name+'.png'));bpy.ops.render.render(write_still=True)
