import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v9.blend'));s=bpy.context.scene;body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V10 rounded earcap, anatomical side shells and boot toe detail');s.collection.children.link(col)
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
silver=mat('V10 brushed silver side shield and toe',(.58,.64,.70),.27,.86);dark=mat('V10 graphite side shell',(.028,.035,.043),.35,.60);rim=mat('V10 metallic dark rim',(.19,.24,.29),.32,.84);red=mat('V10 red lacquer casing detail',(.5,.012,.026),.24,.55);glow=mat('V10 luminous red ornamental detail',(.94,.005,.015),.23,.1,4.0)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Micro chamfer','BEVEL');be.width=min(d*.23,.0012);be.segments=4;return o
def box(n,p,size,m,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Small corner fillet','BEVEL');be.width=min(size)*.22;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def tube(n,p,r,m,cyclic=False):
 p=[q for q in p if q is not None]
 if len(p)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(p)-1);sp.use_cyclic_u=cyclic
 for a,b in zip(sp.points,p):a.co=(*b,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def mesh_patch(n,V,F,ma,thick=.0026):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(ma)
 for p in me.polygons:p.use_smooth=True
 sol=o.modifiers.new('Actual removable panel thickness','SOLIDIFY');sol.thickness=thick;sol.offset=0
 be=o.modifiers.new('Panel filleted borders','BEVEL');be.width=.0009;be.segments=3;return o
def worldtree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();v=[ev.matrix_world@q.co for q in me.vertices];f=[tuple(p.vertices) for p in me.polygons];b=BVHTree.FromPolygons(v,f,all_triangles=False);ev.to_mesh_clear();return b
dg=bpy.context.evaluated_depsgraph_get();bt=worldtree(body,dg)
# Mirror the actual independently authored rounded silver crescents and their screws/indicator details around the rear of
# the cylindrical earcup, not by replacing round headphone with a rectangle.
mirrored=[]
for o in list(s.objects):
 if o.type!='MESH' or 'independent round earcup | ' not in o.name:continue
 k=o.name.split('| ')[-1]
 if k not in ('silver_crescent','silver_crescent_edge','front_status_bezel','front_status_glass','front_service_led','front_fasteners','front_vent_inset','front_vent_slits'):continue
 q=o.copy();q.data=o.data.copy();q.name=o.name.replace('| ','| rear matching ');col.objects.link(q)
 center=Vector((0,-.017,.166));q.matrix_world=Matrix.Translation(center)@Matrix.Diagonal((1,-1,1,1))@Matrix.Translation(-center)@o.matrix_world
 mirrored.append(q)
# Side headband micro decorative geometry to reduce repetitive flat rectangles.
for sign,tag in [(1,'R'),(-1,'L')]:
 for i,a in enumerate([.47,.78,1.1]):
  x=sign*.095*math.cos(a);z=.196+.108*math.sin(a);p=Vector((x,.007,z))
  box(tag+' headband layered anodized side bracket '+str(i),p,(.025,.030,.009),dark,sign*(a-math.pi/2))
  box(tag+' bright inlaid headband edge '+str(i),p+Vector((sign*.006,.008,.006)),(.006,.023,.009),silver,sign*(a-math.pi/2))
  disk(tag+' rear bracket fine circular red indicator',p+Vector((0,.018,.002)),.0028,.004,glow,(0,1,0))
  for dx in [-.006,.006]:disk(tag+' rear tiny decorative screw',p+Vector((dx,.018,-.002)),.0017,.002,silver,(0,1,0))
 # upper arm elbow visual trim and calf side panel, actual side ray fitting, not free-floating.
 def sidepatch(n,rows,ma,off=.007):
  V=[];F=[];last=None;N=31;bound=[]
  for z,y0,y1 in rows:
   row=[]
   for y in np.linspace(y0,y1,N):
    p,nor,k,d=bt.ray_cast(Vector((sign*.80,float(y),z)),Vector((-sign,0,0)))
    if p is None or abs(p.x)<.025:return None
    row.append(p+Vector((sign*off,0,0)))
   idx=len(V);V.extend(row)
   if last is not None:
    for i in range(N-1):F.append([last+i,last+i+1,idx+i+1,idx+i])
   bound.append((row[0],row[-1]));last=idx
  o=mesh_patch(n,V,F,ma,.0030)
  tube(n+' visible forward edge',[x[0] for x in bound],.0014,rim)
  tube(n+' visible rearward edge',[x[1] for x in bound],.0010,rim)
  return o
 # Upper calf metallic curved side cap, rounded black enclosure lower, as actual side-specific reference overlay.
 sidepatch(tag+' lateral upper calf black shell',[
  (-1.012,-.038,.015),(-1.033,-.055,.043),(-1.067,-.056,.054),(-1.095,-.045,.055),
  (-1.119,-.034,.039)],dark,.009)
 sidepatch(tag+' upper shin curved silver side inset',[
  (-1.015,-.036,.014),(-1.035,-.048,.034),(-1.062,-.048,.039),(-1.084,-.037,.032)],silver,.012)
 # longitudinal dark calf side housing, source side shows long grey rail rather than uncovered suit.
 sidepatch(tag+' long lateral calf graphite curved skin',[
  (-1.096,-.027,.042),(-1.14,-.038,.055),(-1.185,-.037,.051),(-1.231,-.033,.040),
  (-1.271,-.027,.025)],dark,.0075)
 # ankle circular ring accent and two small rear LEDs, no electronic functionality
 p=Vector((sign*.139,.005,-1.316))
 disk(tag+' layered ankle side round graphite socket',p,.0175,.008,dark,(sign,0,0))
 disk(tag+' ankle side outer dark metal ring',p+Vector((sign*.006,0,0)),.014,.005,rim,(sign,0,0))
 disk(tag+' ankle side red inset lens',p+Vector((sign*.009,0,0)),.010,.004,glow,(sign,0,0))
 disk(tag+' ankle side darker inner cap',p+Vector((sign*.012,0,0)),.005,.002,red,(sign,0,0))
 # prominent side knee circular visual disk; mount slightly beyond actual existing lateral bezel.
 p=Vector((sign*.132,-.028,-.936))
 disk(tag+' side knee dark layered round visual housing',p,.029,.009,dark,(sign,0,0))
 disk(tag+' lateral knee thin steel flange',p+Vector((sign*.006,0,0)),.023,.004,rim,(sign,0,0))
 disk(tag+' lateral knee concentric outer silver line',p+Vector((sign*.009,0,0)),.016,.003,silver,(sign,0,0))
 disk(tag+' lateral knee dark center',p+Vector((sign*.011,0,0)),.012,.003,dark,(sign,0,0))
 # re-create a larger curved silver toe panel from the actual Bob boot upper. Existing silver toe kept hidden to prevent z-fighting.
 upper=s.objects.get(tag+' boot | upper')
 if upper:
  tr=worldtree(upper,dg)
  for o in list(s.objects):
   if o.name.startswith(tag+' boot | silver_toe'):o.hide_render=True;o.hide_viewport=True
  V=[];F=[];last=None;N=33;bounds=[]
  for y,w in [(-.145,.015),(-.139,.026),(-.131,.032),(-.120,.037),(-.110,.039),(-.101,.035),(-.095,.027),(-.091,.019)]:
   row=[]
   for x in np.linspace(sign*.090-w,sign*.090+w,N):
    p,n,k,d=tr.ray_cast(Vector((float(x),y,-1.10)),Vector((0,0,-1)))
    if p is None:break
    row.append(p+n*.0036)
   if len(row)!=N:continue
   k=len(V);V.extend(row)
   if last is not None:
    for j in range(N-1):F.append([last+j,last+j+1,k+j+1,k+j])
   bounds.append((row[0],row[-1]));last=k
  if F:
   mesh_patch(tag+' new boot silver sculpted toe shell',V,F,silver,.0028)
   tube(tag+' silver toe black perimeter edge',[v[0] for v in bounds]+[v[1] for v in bounds[::-1]],.0016,dark,True)
 # rear heel indicator and actual heel details.
 p=Vector((sign*.09,.064,-1.381));box(tag+' rear heel red light insert',p,(.024,.006,.008),glow)
 for sx in [-1,1]:
  disk(tag+' heel rear tiny dark pin',p+Vector((sx*.015,.002,.008)),.0022,.003,rim,(0,1,0))
# Layered head accessory small red ornamental pieces asymmetric in reference, preserving round earpiece.
# Subtle face details: eyes less warm artificial red, skin with physically-based specular variation.
eye=s.objects.get('Separate organic eyes')
if eye:
 for m in eye.data.materials:
  if not m or not m.use_nodes:continue
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.23;b.inputs['Coat Weight'].default_value=.15;b.inputs['Coat Roughness'].default_value=.15
  for n in m.node_tree.nodes:
   if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':n.inputs[2].default_value=(.72,.77,.83,1)
skin=body.data.materials[1];b=skin.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.52;b.inputs['Specular IOR Level'].default_value=.30;b.inputs['Subsurface Weight'].default_value=.06
# actual image texture count remains 5 known CC0; no private pixel data
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=32;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v10-side.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v10.blend'),compress=True)
(R/'side-study-v10.json').write_text(json.dumps({'rear_earcup_mirrored_independent_parts':len(mirrored),'additional_detail_objects':len(col.objects),'rounded_headset_preserved':True,'boot_actual_surface_rays':True,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('front',(0,-3.7,-.54),(0,0,-.54)),('portrait',(.08,-.97,.20),(0,-.02,.13))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=900;s.render.resolution_y=1100;s.cycles.samples=28
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v10-'+name+'.png'));bpy.ops.render.render(write_still=True)
