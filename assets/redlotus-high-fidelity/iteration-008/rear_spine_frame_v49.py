import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v48.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];torso=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r=.38,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
black=mat('V49 contoured glossy black rear ornamental housing',(.019,.025,.032),.34,.56)
steel=mat('V49 subdued dark brushed frame edge',(.19,.24,.29),.34,.79)
red=mat('V49 small red decorative ring accent',(.48,.008,.021),.32,.42,.45)
trim=mat('V49 dark satin rear harness rib trim',(.12,.16,.20),.39,.73)
corem=mat('V49 deeper translucent-looking blue visual glass',(.018,.13,.25),.26,.25,.78)
def mesh(n,V,F,m,c,thick,bevel):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Independent hollow ornamental shell wall','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('Fine rounded surface edge','BEVEL');be.width=bevel;be.segments=3;return o
def tube(n,P,r,m,c,cyc=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);c.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,c,axis=(0,1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Rounded small visual pin','BEVEL');be.width=min(.0007,d*.25);be.segments=3;return o
core=s.objects.get('Rear cyan center luminous face');assert core is not None
C=sum((core.matrix_world@Vector(q) for q in core.bound_box),Vector())/8
# Source upper back module is a rounded dark U-like housing around blue visual light, rather than a rectangular flat spine.
# Build actual ring surface with central true open region; retain entire original independent spine and wearable elements.
targets=[tree(body)]
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 if o.name.startswith(('Rear central tapered backplate','Independent spine assembly | back_base','Independent spine assembly | back_rim')):targets.append(tree(o))
def support(x,z):
 hits=[]
 for tr in targets:
  p,n,k,d=tr.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
  if p is not None:hits.append(p.y)
 return max(hits) if hits else .075
A=144;B=12;points=[];ys=np.zeros((B,A));base=np.zeros((B,A))
for j in range(B):
 t=j/(B-1)
 for i in range(A):
  a=math.tau*i/A;sn=math.sin(a);co=math.cos(a)
  # lower half tapered, upper half broader under real hair. Smooth continuous silhouette.
  ox=.060*co*(.84+.16*(sn+1)/2)
  oz=(.071 if sn>=0 else .061)*sn
  ix=.0265*co;iz=.0280*sn
  x=C.x+(1-t)*ix+t*ox;z=C.z+(1-t)*iz+t*oz
  surf=support(float(x),float(z))
  y0=max(surf+.0033,C.y-.012+.0035*(1-t))
  ys[j,i]=y0;base[j,i]=y0;points.append((x,z))
# smooth outward envelope—avoid ray discontinuities and guarantee at least 3.3mm above sampled real support.
for _ in range(8):
 prev=ys.copy()
 for j in range(B):
  for i in range(A):
   av=.50*prev[j,i]+.14*(prev[j,(i-1)%A]+prev[j,(i+1)%A])+.11*(prev[max(0,j-1),i]+prev[min(B-1,j+1),i])
   ys[j,i]=max(base[j,i],av)
V=[Vector((float(x),float(ys[j,i]),float(z))) for j in range(B) for i,(x,z) in enumerate(points[j*A:(j+1)*A])]
F=[[j*A+i,j*A+(i+1)%A,(j+1)*A+(i+1)%A,(j+1)*A+i] for j in range(B-1) for i in range(A)]
outer=mesh('V49 independently sculpted rounded upper back housing with open blue ornament recess',V,F,black,torso,.0033,.0008)
tube('V49 dark silver continuous rear frame outer edge',V[-A:],.0015,steel,torso,True)
tube('V49 inner opening curved dark silver rim',V[:A],.0013,steel,torso,True)
# A short red accent and tiny dark silver dots along the actual inner opening; pure visual costume trim.
P=[V[i]+Vector((0,.0012,0)) for i in range(24,48)]
tube('V49 short red decorative crown arc above blue ornament',P,.0009,red,torso)
for j in (0,5,9,12):
 idx=(j*11+7)%A;p=V[-A+idx]+Vector((0,.001,0));disk('V49 small frame silver cosmetic pin '+str(j),p,.0018,.0018,steel,torso)
# Refine original small central blue visual ornament without changing anatomy or functionality; preserve actual independent lens.
T=Matrix.Translation(C)@Matrix.Diagonal((.86,1,.86,1))@Matrix.Translation(-C)
core.matrix_world=T@core.matrix_world;core.data.materials.clear();core.data.materials.append(corem)
# Make overly shiny lower spine ribs darker and more source-like, only actual rear ornaments, keep their independent object layout.
darkened=0
for o in s.objects:
 if o.hide_render or o.type!='MESH':continue
 if ('Independent spine assembly | vertebra_ridges' in o.name or 'rib narrow dark steel trim' in o.name) and o.data.materials:
  o.data.materials[0]=trim;darkened+=1
clasp=s.objects.get('Rear waist bright silver central clasp')
if clasp:clasp.scale.x*=1.13;clasp.scale.z*=1.04
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images);bpy.data.orphans_purge(do_recursive=True)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v49-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v49.blend'),compress=True)
(R/'spine-study-v49.json').write_text(json.dumps({'new_real_open_shell_vertices':len(V),'new_real_open_shell_faces':len(F),'core_center':list(C),'real_surface_support_samples':A*B,'rear_trim_objects_darkened':darkened,'original_blue_ornament_geometry_retained':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V49 rear upper body detail');cam=bpy.data.objects.new('V49 rear upper body detail',d);s.collection.objects.link(cam);cam.location=(.08,1.22,.09);cam.rotation_euler=(Vector((0,.02,-.21))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.70;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1050;s.cycles.samples=40;s.render.filepath=str(R/'v49-back-detail.png');bpy.ops.render.render(write_still=True)
