import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v118.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return V,t
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V119 narrow satin silver knee perimeter',(.38,.44,.48),.31,.82);dark=mat('V119 upper black graphite knee ornament',(.020,.025,.031),.42,.45)
def tube(n,P,r,m,col,cyc=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m)
def mesh(n,V,F,m,col,t=.0012):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent decorative molded surface','SOLIDIFY');so.thickness=t;so.offset=0
 be=o.modifiers.new('Soft edge trim','BEVEL');be.width=.00045;be.segments=3;return o
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
_,bt=tree(body);_,gt=tree(gar);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell'];plate=s.objects[tag+' knee guard | face_plate'];rim=s.objects[tag+' knee guard | face_rim'];slot=s.objects[tag+' knee guard | status_slot'];line=s.objects[tag+' knee guard | status_line']
 # Give the actual dark anterior cap a slightly fuller convex shape, keep perimeter and bottom red detail intact.
 P=[plate.matrix_world@v.co for v in plate.data.vertices];C=center(plate);rx=max(abs(p.x-C.x) for p in P);rz=max(abs(p.z-C.z) for p in P)
 inv=plate.matrix_world.inverted();n=0;maxd=0
 for v in plate.data.vertices:
  p=plate.matrix_world@v.co;u=(p.x-C.x)/rx;w=(p.z-C.z)/rz;k=max(0,1-u*u-w*w)
  # Only smooth outward face, taper to edge and avoid red inlay near low end.
  d=.0032*k*k*(.5+.5*math.exp(-((p.z-C.z)/(.68*rz))**2))
  if d>.00004:p.y-=d;v.co=inv@p;n+=1;maxd=max(maxd,d)
 plate.data.update();bpy.context.view_layer.update();V,tr=tree(plate)
 ma=plate.data.materials[0];b=ma.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.34;b.inputs['Coat Weight'].default_value=.17
 # Actual silhouette perimeter sampled from current cap face, smaller than boundary, provides continuous fine silver edge.
 def hit(x,z):
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p
 P=[]
 for j in range(143):
  a=math.tau*j/143;d=Vector((rx*math.cos(a),0,rz*math.sin(a)));hits=[]
  for r in np.linspace(.68,1.20,75):
   p=hit(C.x+r*d.x,C.z+r*d.z)
   if p is not None:hits.append((float(r),p))
  if not hits:continue
  rr=max(hits,key=lambda q:q[0])[0]*.91;p=hit(C.x+rr*d.x,C.z+rr*d.z)
  if p is not None:P.append(p+Vector((0,-.0015,0)))
 assert len(P)>125,(tag,len(P))
 tube(tag+' V119 real cap fine continuous satin knee border',P,.0011,silver,col,True)
 # A little black upper tab, fitted to actual thigh and existing knee backing where the original has a recessed rectangular visual detail.
 trees=[bt,gt]
 for o in col.objects:
  if not o.hide_render and o.type=='MESH' and o not in (plate,rim,slot,line) and o.name.startswith(tag+' knee guard | '):
   _,t=tree(o);trees.append(t)
 def front(x,z):
  H=[]
  for t in trees:
   q,n,k,d=t.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
   if q is not None:H.append(q)
  return min(H,key=lambda p:p.y) if H else None
 z0=max(p.z for p in V)+.012
 N=21;rows=[];W=[]
 for j in range(23):
  t=j/22;z=z0+(t-.5)*.022;wid=.019*(.67+.33*math.sin(math.pi*t)**.55);row=[]
  for i in range(N):
   p=front(C.x+wid*(2*i/(N-1)-1),z)
   if p is None:row=[];break
   p.y-=.0022;row.append(p)
  if len(row)==N:rows.append(row);W+=row
 assert len(rows)>15
 F=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(len(rows)-1) for i in range(N-1)]
 mesh(tag+' V119 real fitted upper knee black tab',W,F,dark,col,.0016)
 # Source little rectangle on the upper tab, physically conformed and not a functional slot.
 Q=[]
 for x,z in [(C.x-.011,z0-.003),(C.x+.011,z0-.003),(C.x+.011,z0+.0045),(C.x-.011,z0+.0045)]:
  p=front(x,z)
  if p is not None:Q.append(p+Vector((0,-.0035,0)))
 if len(Q)==4:tube(tag+' V119 tiny upper knee graphite-metal rectangular accent',Q,.00085,silver,col,True)
 # Refit existing red accent to new actual plate.
 z=center(line).z;p=hit(C.x,z)
 if p is not None:
  for o,off in ((slot,.0018),(line,.0040)):
   M=o.matrix_world.copy();M.translation+=p+Vector((0,-off,0))-center(o);o.matrix_world=M
 stats[tag]={'actual_convex_face_vertices_reposed':n,'maximum_face_bulge_mm':maxd*1000,'actual_perimeter_points':len(P),'upper_fitted_tab_vertices':len(W)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v119-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v119.blend'),compress=True)
(R/'knee-contour-study-v119.json').write_text(json.dumps({'stats':stats,'draft_not_accepted':True},indent=2))
