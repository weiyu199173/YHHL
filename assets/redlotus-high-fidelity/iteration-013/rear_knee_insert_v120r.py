import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v119.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V120R warm satin silver rear knee cosmetic insert',(.48,.53,.56),.34,.78);dark=mat('V120R graphite rear knee cosmetic trim',(.019,.025,.031),.44,.58)
def tube(n,P,r,m,col,cyc=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m)
def mesh(n,V,F,m,col,t=.0018):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent cosmetic layer thickness','SOLIDIFY');so.thickness=t;so.offset=0
 be=o.modifiers.new('Soft tapered edge','BEVEL');be.width=.0005;be.segments=3;return o
bt=tree(body);gt=tree(gar);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell'];old=[]
 for n in (tag+' silver U-shaped upper calf inset rim',tag+' rear silver upper insert'):
  o=s.objects.get(n)
  if o and not o.hide_render:old.append(n);hide(o)
 shells=[o for o in col.objects if not o.hide_render and o.type=='MESH' and o.name.startswith(tag+' ') and any(k in o.name.lower() for k in ('shin guard | core','rear calf contoured black shell','shin guard | back','shin guard | outer_side'))];sts=[tree(o) for o in shells];print('actual rear support',tag,[o.name for o in shells],old)
 def at(x,z,off=.003):
  H=[]
  for tr in [bt,gt]+sts:
   p,n,k,d=tr.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
   if p is not None:H.append(p)
  return max(H,key=lambda p:p.y)+Vector((0,off,0)) if H else None
 rows=[];V=[];W=29
 for j in range(55):
  t=j/54;z=-.999-.084*t;cx=sg*(.084+.003*t)
  w=.018*(.90+.10*math.sin(math.pi*t))*(1-.20*t**4)
  row=[at(cx+w*(2*i/(W-1)-1),z,.0035+.0008*math.sin(math.pi*i/(W-1))) for i in range(W)]
  if any(p is None for p in row):continue
  rows.append(row);V+=row
 assert len(rows)>45
 F=[(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i) for j in range(len(rows)-1) for i in range(W-1)]
 mesh(tag+' V120R actual elongated tapered rear silver knee insert',V,F,silver,col)
 # A real dark perimeter and U-shaped satin secondary perimeter follow the actual plate side and bottom.
 P=rows[0]+[r[-1] for r in rows[1:-1]]+list(reversed(rows[-1]))+[r[0] for r in reversed(rows[1:-1])]
 tube(tag+' V120R fine fitted graphite backplate perimeter',[p+Vector((0,.0007,0)) for p in P],.0012,dark,col,True)
 Q=[r[-1]+Vector((sg*.0024,.0010,0)) for r in rows]+[p+Vector((0,.0010,-.0024)) for p in reversed(rows[-1])]+[r[0]+Vector((-sg*.0024,.0010,0)) for r in reversed(rows)]
 tube(tag+' V120R actual fitted lower U silver decorative border',Q,.0011,silver,col)
 stats[tag]={'previous_short_trim_hidden':old,'new_supported_rows':len(rows),'actual_mesh_vertices':len(V),'quad_faces':len(F),'actual_border_points':len(Q)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v120r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v120r.blend'),compress=True)
(R/'rear-knee-insert-study-v120r.json').write_text(json.dumps({'stats':stats,'draft_not_accepted':True},indent=2))
