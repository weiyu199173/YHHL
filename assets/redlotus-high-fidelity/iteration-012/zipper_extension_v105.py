import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v104.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mesh(n,V,F,m,solid=0,bev=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 if solid:so=o.modifiers.new('Independent garment decorative wall','SOLIDIFY');so.thickness=solid;so.offset=0
 if bev:be=o.modifiers.new('Soft trim bevel','BEVEL');be.width=bev;be.segments=3
 return o
def tube(n,P,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
def box(V,F,p,sz):
 dx,dy,dz=[x/2 for x in sz];i=len(V);V.extend([p+Vector((x,y,z)) for x,y,z in [(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]]);F.extend([[i+k for k in f] for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
def bbox(o):P=[o.matrix_world@Vector(v) for v in o.bound_box];return min(p.z for p in P),max(p.z for p in P)
tape=s.objects['V29 dark zipper fabric tape independent front garment strip'];panel=next(o for o in s.objects if not o.hide_render and o.type=='MESH' and 'Independent twin-circular collar | center_panel' in o.name)
low=bbox(tape)[1]-.0005;high=bbox(panel)[0]+.0007
assert high-low>.005,(low,high)
bt,gt=tree(body),tree(gar);black=tape.data.materials[0];silver=s.objects['R real individually disconnected metallic zipper tooth mesh'].data.materials[0];steel=s.objects['V29 zipper fabric bound edge 0'].data.materials[0]
def front(x,z,off):
 hits=[]
 for tr in (bt,gt):
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:hits.append(p)
 if not hits:return None
 return min(hits,key=lambda p:p.y)+Vector((0,-off,0))
V=[];F=[];rows=[];W=11
for z in np.linspace(low,high,24):
 row=[front(float(x),float(z),.0039) for x in np.linspace(-.011,.011,W)]
 if any(p is None for p in row):continue
 rows.append(row);j=len(V);V+=row
 if j:
  for k in range(W-1):F.append((j-W+k,j-W+k+1,j+k+1,j+k))
assert len(F)>100
mesh('V105 true upper continuous dark zipper extension',V,F,black,.0016,.0003)
for i in (0,-1):tube('V105 narrow actual upper zipper edge '+str(i),[row[i] for row in rows],.00085,steel)
nt=0
for sg,tag in [(1,'R'),(-1,'L')]:
 V=[];F=[]
 for z in np.arange(low+.0015+(0 if sg>0 else .0016),high-.0005,.00365):
  p=front(sg*.0037,float(z),.007)
  if p is None:continue
  box(V,F,p,(.0064,.0021,.0018));nt+=1
 if F:mesh(tag+' V105 actual upper separate zipper teeth',V,F,silver,0,.0003)
# Replace generic rectangular zipper pendant with source-like tapered silver decorative tab.
old=[]
for o in list(col.objects):
 if not o.hide_render and o.name.startswith('V29 zipper ornamental '):old.append(o.name);hide(o)
z=(low-.041);p=front(0,z,.010);assert p
# Solid visual silhouette, broad upper and tapered lower with a narrow dark notch, separate from its backing.
outline=[(-.0048,.011),(.0048,.011),(.0064,.006),(.0056,-.003),(.0039,-.011),(-.0039,-.011),(-.0056,-.003),(-.0064,.006)]
P=[p+Vector((x,0,dz)) for x,dz in outline];mesh('V105 actual tapered silver jacket pull ornament',P,[tuple(range(len(P)))],silver,.0024,.0006)
P2=[p+Vector((x,-.0018,dz)) for x,dz in [(-.0026,.007),(.0026,.007),(.0026,.002),(-.0026,.002)]]
mesh('V105 dark central decorative notch',P2,[(0,1,2,3)],steel,.0005,.00025)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v105-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v105.blend'),compress=True)
(R/'zipper-extension-study-v105.json').write_text(json.dumps({'actual_tape_top_world_z':low,'actual_neck_panel_bottom_world_z':high,'new_supported_rows':len(rows),'new_actual_teeth':nt,'previous_hanging_tab_pieces_hidden':old,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V105 real collar/chest inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.15,-.80,.06);cam.rotation_euler=(Vector((0,-.01,-.025))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.37;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=900;s.cycles.samples=30;s.render.filepath=str(R/'v105-zipper.png');bpy.ops.render.render(write_still=True)
