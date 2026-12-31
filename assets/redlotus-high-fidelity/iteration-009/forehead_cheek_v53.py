import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v52.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];head=bpy.data.collections['03 Round headphones and crown decorative cables'];face=bpy.data.collections['01 Face, eyes & forehead ornament']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
def at(x,z):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p,n
# Enlarge the existing actual ten-component medallion as one mounted visual assembly.
objects=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('V27 separate forehead medallion')]
assert len(objects)==10
C=sum((center(o) for o in objects),Vector())/len(objects)
p,n=at(.0155,.222);assert p is not None
D=Vector((.0155,p.y-.0035,.222))
A=Matrix.Translation(D)@Matrix.Diagonal((1.86,1.18,1.86,1))@Matrix.Translation(-C)
for o in objects:o.matrix_world=A@o.matrix_world
# Refit decorative leads that previously terminated at small medallion.
affected=0
for o in s.objects:
 if o.hide_render or o.type!='CURVE' or not any(k in o.name.lower() for k in ('forehead','temple')):
  continue
 for sp in o.data.splines:
  if sp.type!='POLY':continue
  P=[o.matrix_world@Vector(v.co[:3]) for v in sp.points]
  if len(P)<2:continue
  d=[(p-C).length for p in P];i=min(range(len(d)),key=d.__getitem__)
  if d[i]>.016:continue
  # Touch only local lead near the ornament, taper within 12mm.
  for j,(v,q) in enumerate(zip(sp.points,P)):
   r=(q-C).length
   if r>.022:continue
   t=max(0,min(1,(.022-r)/.016))**2;goal=A@q;v.co=(*(o.matrix_world.inverted()@q.lerp(goal,t)),1);affected+=1
# More precise tapered turquoise cheek inlay, keep as separate geometry laid against actual skin.
def mat(name,c,r,metal,em=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
outer=mat('V53 cheek dark teal decorative inlay edge',(.022,.095,.115),.40,.35);inner=mat('V53 vivid cyan translucent-looking ornament face',(.030,.56,.68),.23,.22,.65)
arc=bpy.data.collections['Previous studies • omitted from render (recoverable)']
for o in list(face.objects):
 if o.hide_render or 'V40 fitted narrow teal cheek mark edging' not in o.name and 'V40 small actual cyan cheek surface accent' not in o.name:continue
 arc.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arc:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
stats=[]
for tag,scale,off,m in [('outer',1.0,.0014,outer),('inner',.70,.0020,inner)]:
 V=[];F=[];N=9
 for i in range(43):
  t=i/42;z=.144+.021*t;x=.057-.0025*math.sin(math.pi*t)+.0006*t
  wd=scale*(.00025+.0020*math.sin(math.pi*t)**.72)
  row=[]
  for j in range(N):
   q,n=at(x+wd*(j-4)/4,z)
   if q is None:break
   row.append(q+n*off)
  if len(row)!=N:continue
  a=len(V);V+=row
  if a:
   for j in range(N-1):F.append((a-N+j,a-N+j+1,a+j+1,a+j))
 assert F
 me=bpy.data.meshes.new('V53 fitted cheek inlay '+tag);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(me.name,me);face.objects.link(ob);me.materials.append(m)
 for poly in me.polygons:poly.use_smooth=True
 mod=ob.modifiers.new('thin independent molded layer','SOLIDIFY');mod.thickness=.00065;mod.offset=-1
 stats.append(len(V))
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v53-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v53.blend'),compress=True)
(R/'forehead-cheek-study-v53.json').write_text(json.dumps({'actual_medallion_components':len(objects),'medallion_planar_scale':1.86,'aligned_lead_points':affected,'cheek_surface_vertices':stats,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.render.filepath=str(R/'v53-portrait.png');bpy.ops.render.render(write_still=True)
