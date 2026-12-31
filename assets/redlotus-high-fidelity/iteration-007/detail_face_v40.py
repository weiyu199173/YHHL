import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v39.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];facecol=bpy.data.collections['01 Face, eyes & forehead ornament'];headcol=bpy.data.collections['03 Round headphones and crown decorative cables'];neckcol=bpy.data.collections['04 Neck collar and circular ornaments'];torso=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def mat(n,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
dark=mat('V40 hair-thin black decorative lead',(.016,.018,.024),.42,.28);cyan=mat('V40 small luminous cyan cheek detail',(.021,.50,.63),.27,.28,.75);cyanedge=mat('V40 dark teal cheek trim',(.045,.11,.14),.38,.33)
silver=mat('V40 warm brushed silver collar',(.51,.53,.49),.34,.84);seam=mat('V40 dark red tone-on-tone jacket seam',(.15,.012,.021),.47,.08)
def tube(n,P,r,m,c):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);c.objects.link(o);cu.materials.append(m);return o
def torus(n,p,r,minor,m,c,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=p,major_radius=r,minor_radius=minor);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();return o
def mount(path,n,Mx,col):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules'/path));objs=[o for o in s.objects if o not in before];count=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Mx@mw;o.name=n+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);count+=1
 for o in objs:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 return count
# Measurable analysis of the actual center lip gap, on true evaluated anatomy. Only nudge lip edge if measurable
# and the deformation reduces gap, protecting all source-based earlier face structure.
mods=[m for m in body.modifiers if m.type=='SUBSURF'];old=[m.levels for m in mods]
for m in mods:m.levels=m.render_levels
bpy.context.view_layer.update()
def gap(tr):
 rows=[]
 for x in (-.004,0,.004):
  zz=np.linspace(.082,.106,241);hits=[]
  for z in zz:
   p,n,k,d=tr.ray_cast(Vector((x,-1,float(z))),Vector((0,1,0)))
   if p is not None and p.y>-.072:hits.append(float(z))
  if hits:rows.append((x,min(hits),max(hits),len(hits)))
 return rows
before=gap(tree(body));changed=0;accepted=False
if before:
 mid=max(before,key=lambda q:q[3]);center=(mid[1]+mid[2])/2;shift=min(.00045,(mid[2]-mid[1])*.28)
 oldcoords={}
 if shift>.00007 and .084<center<.103:
  for v in body.data.vertices:
   x,y,z=v.co
   if abs(x)>.022 or y>-.078 or abs(z-center)>.011:continue
   w=math.exp(-((z-center)/.0052)**2-((x)/.015)**4);oldcoords[v.index]=v.co.copy();v.co.z-=math.copysign(shift*w,z-center);changed+=1
  body.data.update();bpy.context.view_layer.update();after=gap(tree(body))
  if sum(q[3] for q in after)<=sum(q[3] for q in before):accepted=True
  else:
   for i,p in oldcoords.items():body.data.vertices[i].co=p
   body.data.update();bpy.context.view_layer.update();after=gap(tree(body));changed=0
 else:after=before
else:after=before
for m,l in zip(mods,old):m.levels=l
bpy.context.view_layer.update();bt=tree(body)
def front(x,z,off=.001):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 return None if p is None else p+n*off
# The source has dark warm eyes, not the gray catchlight of the previous wide studio softboxes.
eye=s.objects.get('Separate organic eyes');eyes=0
for m in eye.data.materials if eye else []:
 if not m or not m.use_nodes:continue
 nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 if b is None:continue
 b.inputs['Roughness'].default_value=.245;b.inputs['Coat Weight'].default_value=.06;b.inputs['Coat Roughness'].default_value=.18;b.inputs['Specular IOR Level'].default_value=.25
 if b.inputs['Base Color'].is_linked:
  prev=b.inputs['Base Color'].links[0].from_socket
  bw=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(prev,bw.inputs['Color']);rng=nt.nodes.new('ShaderNodeMapRange');rng.inputs['From Min'].default_value=.12;rng.inputs['From Max'].default_value=.62;rng.inputs['To Min'].default_value=.73;rng.inputs['To Max'].default_value=0;nt.links.new(bw.outputs[0],rng.inputs['Value'])
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[2].default_value=(.61,.51,.52,1);nt.links.new(prev,mix.inputs[1]);nt.links.new(rng.outputs['Result'],mix.inputs[0]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
 eyes+=1
# Fine local original authored face mask, preserve licensed skin image; no projected concept colors.
skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Specular IOR Level'].default_value=.32;b.inputs['Subsurface Weight'].default_value=.065
mask=body.data.color_attributes['MakeupMasksV11'];num=0
for v in body.data.vertices:
 c=mask.data[v.index].color
 if max(c[:3])<.0001:continue
 c[0]=min(.80,c[0]*1.04);c[1]=min(1,c[1]*1.09);c[2]=min(.99,c[2]*1.14);num+=1
for node in nt.nodes:
 if node.type=='MIX_RGB':
  a=node.inputs[2].default_value
  if node.blend_type=='MULTIPLY' and abs(a[0]-.89)<.025 and abs(a[1]-.82)<.06:node.inputs[2].default_value=(.83,.76,.755,1)
  elif node.blend_type=='MIX' and abs(a[0]-.115)<.028 and a[1]<.03:node.inputs[2].default_value=(.092,.014,.021,1)
  elif node.blend_type=='MIX' and abs(a[0]-.32)<.04 and a[1]<.10:node.inputs[2].default_value=(.285,.053,.063,1)
# Small distinctive temple clasp mounted on real swept forelock/skin, as visible on original upper-body drawing.
hairtrees=[]
for o in bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'].objects:
 if o.type=='MESH' and not o.hide_render and (o.name.startswith('V17 true fitted continuous') or o.name.startswith(('V22 independently swept','V17 separated swept'))):hairtrees.append(tree(o))
def foremost(x,z):
 P=[]
 for tr in [bt]+hairtrees:
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:P.append(p)
 return min(P,key=lambda p:p.y) if P else None
p=foremost(-.059,.207);assert p is not None
axis=Vector((-.23,-.96,.10)).normalized();p+=axis*.0017
Mx=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()@Matrix.Rotation(.12,4,'Z')@Matrix.Diagonal((.82,.82,.82,1))
mounted=mount('temple-ornament-v40.glb','V40 left silver temple clasp ornament',Mx,headcol);assert mounted==8
P=[]
for x,z in [(-.055,.208),(-.044,.218),(-.034,.228),(-.024,.225),(-.013,.221)]:
 q=foremost(x,z)
 if q is not None:P.append(q+Vector((0,-.002,0)))
tube('V40 thin decorative temple-to-forehead hair lead',P,.0008,dark,headcol)
# Real cyan cheek accent trace at source-like position, along skin surface, with dark narrow surrounding line.
for o in list(s.objects):
 if o.type=='CURVE' and 'cheek cyan accent' in o.name.lower():hide(o)
P=[]
for t in np.linspace(0,1,32):
 x=.057-.0022*math.sin(float(t)*math.pi);z=.145+.017*float(t)
 p=front(x,z,.00135)
 if p:P.append(p)
tube('V40 fitted narrow teal cheek mark edging',P,.0016,cyanedge,facecol)
tube('V40 small actual cyan cheek surface accent',[p+Vector((0,-.001,0)) for p in P],.00095,cyan,facecol)
# Source's central collar contains differently sized concentric ornamental motifs.
for o in list(s.objects):
 if o.name.startswith(('Collar fine concentric brushed ornament','Collar dark inner concentric ornament','Collar small dark center')):
  if o.name.endswith('1'):
   o.scale*=1.20
   if 'brushed ornament' in o.name:o.data.materials[0]=silver
  elif o.name.endswith(('0','2')):o.scale*=.88
# Remove over-prominent circular front breast piping, replace with subtle actual tailored red seams near top.
nremoved=0
for o in list(s.objects):
 if o.hide_render:continue
 if any(k in o.name for k in ('fine sculpted black front seam 0','silver chest contour')):
  hide(o);nremoved+=1
 if o.type=='MESH' and 'silver chest clasp' in o.name:o.scale*=.86
gar=s.objects.get('V38 dense anatomical sculpted flexible suit shell');gt=tree(gar) if gar else bt
for sg,tag in [(1,'R'),(-1,'L')]:
 P=[]
 for x,z in [(sg*.020,-.066),(sg*.037,-.074),(sg*.061,-.091),(sg*.076,-.113),(sg*.082,-.137)]:
  p,n,k,d=gt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p:P.append(p+n*.0008)
 tube(tag+' V40 subtle red tailored upper jacket seam',P,.0007,seam,torso)
# Complete unchanged camera rig and independent geometry. No image replacement.
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v40-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v40.blend'),compress=True)
(R/'face-detail-study-v40.json').write_text(json.dumps({'measured_lip_gap_ray_rows_before':before,'measured_lip_gap_ray_rows_after':after,'small_lip_edge_vertex_changes':changed,'change_retained':accepted,'eye_materials_adjusted':eyes,'face_mask_points':num,'temple_bob_meshes':mounted,'old_chest_heavy_seams_removed':nremoved,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=48;s.render.filepath=str(R/'v40-portrait.png');bpy.ops.render.render(write_still=True)
