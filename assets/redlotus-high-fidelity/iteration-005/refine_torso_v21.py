import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v20.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit');dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
col=bpy.data.collections.new('V21 sculpted front harness and complex layered abdomen/belt detail');s.collection.children.link(col)
def material(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
black=material('V21 graphite flexible ribbed harness',(.018,.024,.032),.48,.18);armor=material('V21 graphite visual hardware',(.022,.027,.036),.29,.72);silver=material('V21 brushed silver layered hardware',(.55,.62,.69),.28,.87);steel=material('V21 dark satin steel',(.17,.22,.26),.33,.79);red=material('V21 rich scarlet ornamental accent',(.44,.010,.018),.29,.55);glow=material('V21 tiny red status light',(.82,.005,.013),.24,.12,3)
def front(x,z,offset=.006):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 if p is None:return None
 return p+n*offset
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,m,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Radius on separate ornament edge','BEVEL');be.width=min(size)*.22;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine machined rim','BEVEL');be.width=min(d*.20,.001);be.segments=3;return o
def tube(n,p,r,m,bez=False):
 p=[q for q in p if q is not None]
 if len(p)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.resolution_u=24
 if bez:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(p)-1)
  for q,v in zip(p,sp.bezier_points):v.co=q;v.handle_left_type=v.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(p)-1)
  for q,v in zip(p,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def conform(n,g,r,m,off=.006):
 pts=[]
 for a,b in zip(g,g[1:]):
  for i in range(14):
   t=i/14;pts.append(front(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,off))
 pts.append(front(g[-1][0],g[-1][1],off));return tube(n,pts,r,m)
# Existing rigid central decorative case was nonlinearly distorted by the V14 proportional warp.
# Preserve the old as hidden, mount genuine original independent Bob case uniformly so spiral remains circular.
for o in list(s.objects):
 if o.name.startswith('Independent abdominal visual panel | '):o.hide_render=True;o.hide_viewport=True
 if o.name.startswith(('R belt individual pouch','L belt individual pouch','R pouch metal face','L pouch metal face','R pouch red LED','L pouch red LED')):o.hide_render=True;o.hide_viewport=True
p=front(0,-.332,.014);before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/'abdomen-reference.glb'));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new('V21 rigidly remounted original abdominal decorative panel');s.collection.children.link(cl)
T=Matrix.Translation(p)@Matrix.Diagonal((1.22,1.0,1.22,1));mounted=0
for o in objs:
 if o.type!='MESH':continue
 mw=o.matrix_world.copy();o.parent=None;o.matrix_world=T@mw;o.name='V21 abdomen | '+o.name
 for cc in list(o.users_collection):cc.objects.unlink(o)
 cl.objects.link(o);mounted+=1
for o in objs:
 if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
# A broader black support plate beneath the new central apparatus, tapering and following the actual waist shape.
def surface_panel(n,rows,m,off=.008,thick=.003):
 V=[];F=[];last=None;N=27
 for z,w in rows:
  row=[front(float(x),z,off) for x in np.linspace(-w,w,N)]
  if any(p is None for p in row):continue
  a=len(V);V+=row
  if last is not None:
   for j in range(N-1):F.append([last+j,last+j+1,a+j+1,a+j])
  last=a
 if not F:return
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Actual independent plate wall','SOLIDIFY');so.thickness=thick;so.offset=0;be=o.modifiers.new('Fitted plate edge rounding','BEVEL');be.width=.0012;be.segments=3
surface_panel('Wider fitted black central belly mount', [(-.245,.044),(-.266,.055),(-.31,.057),(-.355,.058),(-.405,.048),(-.433,.044)],armor,.007,.0035)
for sign,tag in [(1,'R'),(-1,'L')]:
 for j,z in enumerate(np.linspace(-.060,-.138,11)):
  x=sign*(.086+.016*math.sin(j/10*math.pi*.65));p=front(x,float(z),.019)
  if p:
   box(tag+' separately fitted shoulder harness rounded rib %02d'%j,p,(.024,.012,.0085),black,sign*.22)
   if j in [2,7]:box(tag+' silver rim on shoulder rib '+str(j),p+Vector((0,-.007,0)),(.019,.0045,.004),steel,sign*.22)
 # layered quick-release-style ornamental clasp near upper chest, source visibly complex rather than flat blocks.
 p=front(sign*.082,-.112,.024)
 if p:
  box(tag+' upper shoulder clasp black body',p,(.043,.018,.021),armor,sign*-.62)
  box(tag+' upper silver beveled clasp face',p+Vector((0,-.011,.005)),(.034,.008,.012),silver,sign*-.62)
  disk(tag+' upper clasp tiny circular red center',p+Vector((sign*.010,-.017,-.002)),.004,.003,red)
  for dx in [-.013,.013]:disk(tag+' upper clasp miniature fastener',p+Vector((dx,-.015,.006)),.0028,.003,steel)
 # twin narrow zipper silver edges following actual red jacket, preserving old individually modeled teeth.
 conform(tag+' bright fine zipper parallel track',[(sign*.007,z) for z in np.linspace(-.074,-.253,18)],.0010,silver,.007)
 # complex case border flanking the central belly module; physical layered strips and insets.
 for i,z in enumerate([-.285,-.317,-.349,-.382,-.410]):
  p=front(sign*.050,z,.017)
  if p:
   box(tag+' belly case narrow black side relief '+str(i),p,(.011,.009,.019),armor)
   if i in [0,3]:disk(tag+' small abdominal red pin',p+Vector((0,-.006,0)),.0026,.0025,glow)
   else:box(tag+' tiny silver abdominal insert',p+Vector((0,-.005,0)),(.008,.004,.004),steel)
 # separate black angled hip pouch and little metallic clasp, fewer repetitive squares.
 signoffset=.007 if sign==1 else -.004
 p=front(sign*.110,-.459+signoffset,.030)
 if p:
  box(tag+' tapered hip dark upper case enclosure',p,(.049,.023,.041),armor,sign*.33)
  box(tag+' hip panel silver rim',p+Vector((sign*.003,-.012,.006)),(.033,.008,.013),silver,sign*.33)
  disk(tag+' hip side red visual marker',p+Vector((sign*.016,-.016,-.004)),.0032,.004,red)
# Asymmetrical oblique silver line across belly as in source design. Genuine geometry follows curved surface.
guide=[(-.091,-.326),(-.075,-.297),(-.045,-.277),(-.014,-.259),(.020,-.247)]
pts=[front(x,z,.034) for x,z in guide]
tube('Asymmetric silver oblique decorative torso lead',pts,.0031,silver,True)
for i,p in enumerate([pts[0],pts[-1]]):
 if p:disk('Oblique lead dark circular retaining ornament '+str(i),p,.006,.005,armor);disk('Oblique lead small silver fastener '+str(i),p+Vector((0,-.003,0)),.0025,.003,silver)
# Lower center decorative case now has two asymmetric silver mounting details per source.
for x,z,angle in [(.041,-.442,-.39),(-.039,-.486,.22)]:
 p=front(x,z,.032)
 if p:box('Angled lower waist silver fixture',p,(.052,.013,.013),silver,angle)
# preserve packed source images (only permitted five native CC0)
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=48;s.render.resolution_x=1100;s.render.resolution_y=1600;s.render.filepath='//v21-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v21.blend'),compress=True)
(R/'torso-study-v21.json').write_text(json.dumps({'rigid_original_bob_abdominal_meshes_reimported':mounted,'new_harness_and_torso_mesh_curve_objects':len(col.objects),'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40
  for o in s.objects:
   if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.89;o.location.x-=.30
   if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.72
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v21-'+name+'.png'));bpy.ops.render.render(write_still=True)
