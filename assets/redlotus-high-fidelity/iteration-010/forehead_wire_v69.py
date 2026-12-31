import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v68.blend'));s=bpy.context.scene
head=bpy.data.collections['03 Round headphones and crown decorative cables'];face=bpy.data.collections['01 Face, eyes & forehead ornament'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
body=s.objects['Continuous organic body and flexible suit']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
bt=tree(body);trees=[bt]
for o in hair.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('front','forehead','asymmetric wave','crest ridge','hair base cap')):continue
 trees.append(tree(o))
# This decorative line follows actual skin / hair geometry, not the source image pixels. No functional electronic part.
def sample(x,z):
 hits=[]
 for tr in trees:
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:hits.append(p)
 return min(hits,key=lambda q:q.y) + Vector((0,-.0018,0)) if hits else None
def mat(name,c,r,metal):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
dark=mat('V69 matte thin black decorative forehead lead',(.018,.019,.022),.50,.18)
ruby=mat('V69 subtle dark burgundy accent wire',(.14,.015,.022),.40,.25)
hidden=[]
for o in list(s.objects):
 if o.hide_render or o.type!='CURVE':continue
 n=o.name.lower()
 if any(k in n for k in ('forehead fine lead','v40 thin decorative temple-to-forehead hair lead')):
  hide(o);hidden.append(o.name)
def path(G):
 G=[Vector(v) for v in G];out=[]
 for i in range(len(G)-1):
  a,b,c,d=G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)]
  for j in range(15):
   t=j/15;v=.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
   p=sample(v.x,v.y)
   if p:out.append(p)
 p=sample(G[-1].x,G[-1].y)
 if p:out.append(p)
 return out
def tube(n,P,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);head.objects.link(o);cu.materials.append(m)
# Form source-like asymmetrical branching path from cyan medallion left across brow and down near outer cheek.
P=path([(.0155,.222),(.004,.222),(-.016,.219),(-.031,.208),(-.042,.190),(-.052,.170),(-.060,.161)])
Q=path([(-.031,.208),(-.045,.221),(-.056,.235),(-.069,.247)])
assert len(P)>70 and len(Q)>35
tube('V69 real curved forehead-to-left face decorative wire',P,.00067,dark)
tube('V69 real branching crown decorative wire',Q,.00053,dark)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v69-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v69.blend'),compress=True)
(R/'forehead-wire-study-v69.json').write_text(json.dumps({'old_leads_hidden':hidden,'actual_main_path_surface_points':len(P),'actual_branch_surface_points':len(Q),'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=850;s.render.resolution_y=1020;s.cycles.samples=28;s.render.filepath=str(R/'v69-portrait.png');bpy.ops.render.render(write_still=True)
