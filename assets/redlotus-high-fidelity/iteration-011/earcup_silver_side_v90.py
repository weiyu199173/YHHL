import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v89.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
def raytree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();b=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return b
def material(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;return q
silver=material('V90 side fitted satin silver ornamental crescent',(.58,.62,.68),.33,.83);dark=material('V90 narrow dark earcup panel gasket',(.021,.026,.035),.43,.62);red=material('V90 deep red earcup ornamental accent',(.36,.009,.023),.27,.57)
def tube(n,P,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m);return ob
def mesh(n,V,F,m,t=.0014):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent decorative plate thickness','SOLIDIFY');so.thickness=t;so.offset=0
 be=o.modifiers.new('Soft rim chamfer','BEVEL');be.width=.00045;be.segments=3
 return o
def sphere(n,p,sg,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=p);o=bpy.context.object;o.name=n;o.scale=(.27,1,1)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 names=('inner_gasket','disc_housing','arc_segments','arc_bottom','metal_bezel','inner_disc','inner_ring','central_cap','center_recess','center_trim')
 group=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' independent round earcup | ') and o.name.split(' | ',1)[1] in names]
 assert len(group)==len(names),[o.name for o in group]
 C=Vector((sg*.115,-.017,.166));T=Matrix.Translation(Vector((0,.012,0)))@Matrix.Translation(C)@Matrix.Diagonal((1,.87,.91,1))@Matrix.Translation(-C)
 for o in group:o.matrix_world=T@o.matrix_world
 base=s.objects[tag+' independent round earcup | case'];bpy.context.view_layer.update();bt=raytree(base)
 rows=[]
 # Real side-facing crescent, sampled from existing case face, not projected artwork.
 for j in range(63):
  t=j/62;z=.121+.089*t;zrel=(z-.166)/.057
  edge=-.017-.051*math.sqrt(max(0,1-zrel*zrel))+.004
  end=edge+.021*(.54+.46*math.sin(math.pi*t)**.65)
  row=[]
  for i in range(19):
   y=edge+(end-edge)*i/18;p,n,k,d=bt.ray_cast(Vector((sg*.45,y,z)),Vector((-sg,0,0)))
   if p is None:row=[];break
   p.x+=sg*(.0035+.0010*math.sin(math.pi*i/18)*math.sin(math.pi*t));row.append(p)
  if len(row)==19:rows.append((j,row))
 seg=[]
 for j,row in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,row))
 S=max(seg,key=len);assert len(S)>45,len(S)
 V=[p for _,row in S for p in row];F=[]
 for j in range(len(S)-1):
  for i in range(18):
   a=j*19+i;f=(a,a+1,a+20,a+19);F.append(f if sg>0 else tuple(reversed(f)))
 mesh(tag+' V90 actual fitted side silver crescent surface',V,F,silver,.0015)
 for k in (0,-1):tube(tag+' V90 side silver panel dark bound '+str(k),[row[k]+Vector((sg*.0008,0,0)) for _,row in S],.00075,dark)
 # Crown-like red inset on actual panel surface, independent shape not UI graphic.
 q=S[int(len(S)*.76)][1][9];sphere(tag+' V90 side upper red inset',q+Vector((sg*.0015,0,0)),sg,.0041,red)
 q2=S[int(len(S)*.23)][1][9];sphere(tag+' V90 side lower small red inset',q2+Vector((sg*.0015,0,0)),sg,.0021,red)
 stats[tag]={'offset_round_disc_parts':len(group),'rearward_offset_mm':12,'actual_surface_rows':len(S),'surface_vertices':len(V),'independent_new_parts':5}
# Anonymous inventory of visible art cables, no new routing this pass.
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 if any(k in o.name.lower() for k in ('cable','wire','lead','fiber','arc','loop')) and 'earcup |' not in o.name:
  print('CABLE',o.name,o.type,[(round(min((o.matrix_world@Vector(v))[i] for v in o.bound_box),3),round(max((o.matrix_world@Vector(v))[i] for v in o.bound_box),3)) for i in range(3)])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v90-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v90.blend'),compress=True)
(R/'earcup-silver-side-study-v90.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V90 true side head inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.0,-.02,.16);c.rotation_euler=(Vector((0,0,.16))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=25;s.render.filepath=str(R/'v90-side-head-study.png');bpy.ops.render.render(write_still=True)
