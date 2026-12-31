import bpy,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v3.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
# Correct the reference waist and narrower shoulder silhouette across independent attached pieces in world space.
def warp(p):
 p=p.copy();x,y,z=p
 if -.475<z<-.08 and abs(x)<.195:
  w=math.exp(-((z+.296)/.142)**4)*smooth((.198-abs(x))/.055)
  p.x*=1-.13*w
  p.y*=1-.04*w
 return p
seen=set()
for o in list(s.objects):
 if o.type=='MESH' and o.name!='Studio floor':
  inv=o.matrix_world.inverted()
  if o.data in seen:o.data=o.data.copy()
  seen.add(o.data)
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   if -.475<p.z<-.08 and abs(p.x)<.195:v.co=inv@warp(p)
 elif o.type=='CURVE' and not any(k in o.name.lower() for k in ('hair','fiber','crown','ponytail','loop','sweep','arc')):
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type=='BEZIER':
    for v in sp.bezier_points:
     v.co=inv@warp(o.matrix_world@v.co);v.handle_left=inv@warp(o.matrix_world@v.handle_left);v.handle_right=inv@warp(o.matrix_world@v.handle_right)
   else:
    for v in sp.points:
     q=inv@warp(o.matrix_world@Vector(v.co[:3]));v.co=(*q,1)
# Remove incorrect upper thigh belt and protruding block-like glove plates. Leave true lower strap and separate base leather.
for o in list(s.objects):
 if o.name.startswith(('R fitted thigh band 0','L fitted thigh band 0','R thigh band clasp 0','L thigh band clasp 0','R articulated red glove back','L articulated red glove back','R separate glove knuckle trim','L separate glove knuckle trim')):
  bpy.data.objects.remove(o,do_unlink=True);continue
 # main shoulder cap narrower, independent module assembly
 if 'shoulder pauldron |' in o.name:
  sign=1 if o.name.startswith('R') else -1
  p=Vector((sign*.156,.012,-.066));o.matrix_world=Matrix.Translation(p)@Matrix.Diagonal((.93,.96,.92,1))@Matrix.Translation(-p)@o.matrix_world
# reshape upper head cables to match rounded shorter halo, not sharp overshooting profile.
for o in s.objects:
 if o.name=='upper crown arc':
  for sp in o.data.splines:
   for v in sp.bezier_points:
    if v.co.z>.26:v.co.z=.26+(v.co.z-.26)*.78;v.handle_left_type=v.handle_right_type='AUTO'
 if o.name=='Auburn ponytail hair cards':
  for m in o.data.materials:
   if m and m.use_nodes:m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.69
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
def ray(x,z,back=False,off=.006):
 p,n,k,d=tree.ray_cast(Vector((x,1 if back else -1,z)),Vector((0,-1 if back else 1,0)));return p+n*off if p is not None else None
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
red=mat('V4 polished oxblood lacquer',(.51,.012,.024),.23,.55);black=mat('V4 satin carbon case',(.024,.032,.041),.32,.57);silver=mat('V4 edge bright titanium',(.62,.66,.70),.26,.87);steel=mat('V4 brushed dark steel',(.20,.25,.30),.31,.84);light=mat('V4 red visual status bead',(.74,.003,.008),.22,.1,4)
col=bpy.data.collections.new('V4 individually editable costume surface layers');s.collection.children.link(col)
def put(o,name,m):
 o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,m,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Soft corner','BEVEL');be.width=min(size)*.19;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,rad,depth,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=rad,depth=depth,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Chamfer','BEVEL');be.width=min(depth*.2,.001);be.segments=3;return o
def curve(n,pts,rr,m,bezier=False):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=rr;cu.bevel_resolution=3;cu.resolution_u=16
 if bezier:
  sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
  for pt,p in zip(sp.bezier_points,pts):pt.co=p;pt.handle_left_type=pt.handle_right_type='AUTO'
 else:
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  for pt,p in zip(sp.points,pts):pt.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
# Proper topology-backed curved glove back panels are fitted using actual raycast surfaces.
def sidepatch(name,sg,z0,z1,y0,y1,mat,offset=.004):
 V=[];F=[];inds={};rows=12;cols=12
 for j in range(rows):
  t=j/(rows-1);z=z0+(z1-z0)*t
  for i in range(cols):
   h=i/(cols-1);y=y0+(y1-y0)*h
   # taper outline into a rounded diamond at wrists and knuckles
   if ((h-.5)/.57)**2+((t-.5)/.60)**4>1:continue
   p,n,k,d=tree.ray_cast(Vector((sg*.65,y,z)),Vector((-sg,0,0)))
   if p is not None and abs(p.x)>.225:inds[(j,i)]=len(V);V.append(p+n*offset)
 for j in range(rows-1):
  for i in range(cols-1):
   ks=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
   if all(k in inds for k in ks):F.append([inds[k] for k in ks])
 if len(F)<4:return
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Independent armor wall','SOLIDIFY');so.thickness=.0022;so.offset=0;be=o.modifiers.new('Edge microfillet','BEVEL');be.width=.001;be.segments=3
 return o
for sign,tag in [(1,'R'),(-1,'L')]:
 sidepatch(tag+' geometric fitted dorsal glove red shield',sign,-.541,-.606,-.076,.005,red)
 sidepatch(tag+' smaller knuckle front red plate',sign,-.606,-.632,-.072,.0,red)
 sidepatch(tag+' dark trim around glove panel',sign,-.544,-.554,-.070,-.004,black,.006)
 # front chest and shoulder sockets: layered circular and angled steel couplers rather than repeated square boxes.
 for x,z in [(.110,-.087),(.088,-.162),(.092,-.228),(.110,-.348)]:
  p=ray(sign*x,z,False,.021)
  if p:
   box(tag+' harness sculpted coupler',p,(.026,.018,.032),black,sign*.24)
   box(tag+' bright coupler clasp',p+Vector((0,-.010,.003)),(.022,.010,.012),silver,sign*.24)
   disk(tag+' inset small fastening point',p+Vector((0,-.017,-.006)),.004,.004,steel)
 # Shoulder trim follows the armor outer silhouette rather than covering the entire cap.
 curve(tag+' silver shoulder rim upper geometry',[(sign*.124,-.042,-.046),(sign*.155,-.049,-.031),(sign*.183,-.043,-.039),(sign*.202,-.026,-.065)],.0030,silver,True)
 # Rounded distinct bicep decorative cable and elbow cuff.
 curve(tag+' curved upper arm silver cord',[(sign*.163,-.043,-.091),(sign*.201,-.065,-.15),(sign*.224,-.041,-.21),(sign*.206,-.055,-.245)],.0022,silver,True)
 curve(tag+' upper arm scarlet lead',[(sign*.188,-.011,-.118),(sign*.225,.021,-.157),(sign*.228,.008,-.211),(sign*.215,-.018,-.245)],.0019,red,True)
 # More complex belt side covers; independent little ports, not a single repeated case.
 for j,(x,z) in enumerate([(.11,-.407),(.135,-.431),(.104,-.458)]):
  p=ray(sign*x,z,False,.027)
  if p:
   box(tag+' stepped belt angular case '+str(j),p,(.046,.032,.032),black,sign*(.20+.12*j))
   box(tag+' brushed metal inlaid belt upper cap '+str(j),p+Vector((0,-.019,.009)),(.032,.008,.011),silver,sign*.28)
   disk(tag+' belt vivid red marker',p+Vector((sign*.009,-.022,-.006)),.0032,.003,light)
   for dx in (-.009,0,.009):box(tag+' belt side rib',p+Vector((dx,-.018,-.008)),(.005,.007,.015),steel)
 # Visible narrow bright border on shin front and knee below dark base.
 for side in [-1,1]:
  pts=[Vector((sign*.088+side*x,-.079,z)) for x,z in [(.014,-1.032),(.022,-1.08),(.020,-1.17),(.016,-1.26),(.011,-1.33)]]
  curve(tag+' shin silver thin edge '+str(side),pts,.0015,steel,True)
 # Extra red visible ankle side marker on separate circular bezel
 p=Vector((sign*.138,-.008,-1.326))
 disk(tag+' ankle ornament circular bezel',p,.012,.004,black,(sign,0,0))
 disk(tag+' ankle red luminous insert',p+Vector((sign*.004,0,0)),.0075,.004,light,(sign,0,0))
 # red V beneath knee shaped into angular independent plate paths
 pts=[ray(sign*x,z,False,.011) for x,z in [(.044,-.979),(.060,-1.005),(.085,-1.022),(.111,-1.005),(.130,-.98)]]
 curve(tag+' knee red lower border',pts,.0042,red,False)
# physically more glossy red lacquered flexible coating, while black webbing remains matte.
suit=body.data.materials[0];nt=suit.node_tree;b=nt.nodes.get('Principled BSDF')
vc=next(n for n in nt.nodes if n.type=='VERTEX_COLOR');sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],sep.inputs['Color']);rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['From Min'].default_value=.015;rough.inputs['From Max'].default_value=.39;rough.inputs['To Min'].default_value=.56;rough.inputs['To Max'].default_value=.29;nt.links.new(sep.outputs['Red'],rough.inputs['Value']);nt.links.new(rough.outputs['Result'],b.inputs['Roughness'])
coat=nt.nodes.new('ShaderNodeMapRange');coat.inputs['From Min'].default_value=.02;coat.inputs['From Max'].default_value=.38;coat.inputs['To Min'].default_value=.04;coat.inputs['To Max'].default_value=.58;nt.links.new(sep.outputs['Red'],coat.inputs['Value']);nt.links.new(coat.outputs['Result'],b.inputs['Coat Weight']);b.inputs['Coat Roughness'].default_value=.26
# exact packed CC0 images only; purge unused orphan data before export.
bpy.data.orphans_purge(do_recursive=True)
assert set(i.name for i in bpy.data.images)=={'brown_eye.png','eyebrow001.png','eyelashes01.png','ponytail01_diffuse.png','young_lightskinned_female_diffuse3.png'}
assert all(i.packed_file for i in bpy.data.images)
s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v4-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v4.blend'),compress=True)
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('quarter',(2.4,-2.9,-.50),(0,0,-.54))]:
 cam=s.camera;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(R/('v4-'+name+'.png'));bpy.ops.render.render(write_still=True)
