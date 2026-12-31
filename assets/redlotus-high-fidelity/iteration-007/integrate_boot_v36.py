import bpy,bmesh,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v33.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hidden(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:o.users_collection[0] if False else c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
silver=mat('V36 rounded real toe satin silver',(.54,.60,.66),.31,.88);dark=mat('V36 flexible charcoal footwear panel',(.020,.024,.028),.49,.10);red=mat('V36 red shoe tongue leather',(.36,.012,.026),.39,.13);steel=mat('V36 brushed gunmetal edge detail',(.17,.21,.25),.32,.80);black=mat('V36 black crossed laces',(.011,.013,.016),.63,0);glow=mat('V36 luminous red decorative ankle detail',(.84,.005,.016),.24,.12,2.2)
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mesh(n,V,F,m,col,thickness=0,bevel=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if thickness:so=o.modifiers.new('Separate fitted wall','SOLIDIFY');so.thickness=thickness;so.offset=0
 if bevel:be=o.modifiers.new('Fine edge chamfer','BEVEL');be.width=bevel;be.segments=3
 return o
def tube(n,P,r,m,col,cyc=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for q,p in zip(sp.points,P):q.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,col,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Rounded trim','BEVEL');be.width=min(.0007,d*.25);be.segments=4;return o
def torus(n,p,r,minor,m,col,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=p,major_radius=r,minor_radius=minor);o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();return o
def toe_patch(o,tag,col):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.transform(bm,matrix=ev.matrix_world,verts=list(bm.verts));ev.to_mesh_clear()
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 # Actual continuous upper surface cut, no separate guessed toe sheet with slit.
 for p,n,outer,inner in [(Vector((0,-.089,0)),Vector((0,1,0)),True,False),(Vector((0,0,-1.399)),Vector((0,0,1)),False,True)]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=p,plane_no=n,clear_outer=outer,clear_inner=inner)
 bm.normal_update();bad=[f for f in bm.faces if f.normal.z<-.63]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 bm.normal_update()
 for v in bm.verts:v.co+=v.normal*.0019
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 edges=[(e.verts[0].co.copy(),e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
 me=bpy.data.meshes.new(tag+' V36 continuous fitted real silver toe cap');bm.to_mesh(me);fc=len(bm.faces);bm.free()
 obj=bpy.data.objects.new(me.name,me);col.objects.link(obj);me.materials.append(silver)
 for p in me.polygons:p.use_smooth=True
 so=obj.modifiers.new('Detachable real toe wall','SOLIDIFY');so.thickness=.00145;so.offset=0
 be=obj.modifiers.new('Rounded edge','BEVEL');be.width=.00055;be.segments=3
 # Seam exactly on new shape along rear cut; preserve physical upper curve rather than bridge unrelated points.
 pts=[p for a,b in edges for p in (a,b) if abs(p.y+.089)<.003 and p.z>-1.396]
 pts=sorted({tuple(round(x,5) for x in p):p for p in pts}.values(),key=lambda p:p.x)
 if len(pts)>3:tube(tag+' V36 toe upper fitted dark seam',pts,.00065,dark,col)
 return fc
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];old_ankle=s.objects.get(tag+' boot | ankle_shell')
 # Keep the visible leg cuff and existing ankle collar ornaments; discard only superseded shoe geometry.
 for o in list(col.objects):
  n=o.name
  if (n.startswith(tag+' boot | ') and any(k in n for k in (' sole',' upper','vamp_red','lace_','heel_clip','heel_led'))) or any(k in n for k in ('V20 trimmed continuous','V20 toe shell actual','toe shell actual rear black','V24 independent red ankle tongue','V24 real dark eyelet','real black crosswise boot lace','front ankle black indicator housing','vivid ankle red accent')):
   hidden(o)
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/boot-upper-v35.glb'));objs=[o for o in s.objects if o not in before]
 A=Matrix.Translation(Vector((sg*.090,0,-1.420)))@Matrix.Diagonal((sg*.97,.92,1.01,1));mounted={}
 for o in objs:
  if o.type!='MESH':continue
  name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=A@mw;o.name=tag+' V36 new rounded boot | '+name
  if name not in ('upper','sole','sole_seal','heel_side_label'):
   # V35 silver shell is not good enough; old ankle cuff is more useful for the source design.
   hidden(o);continue
  if col not in o.users_collection:col.objects.link(o)
  for c in tuple(o.users_collection):
   if c!=col:c.objects.unlink(o)
  mounted[name]=o
 for o in objs:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert set(mounted)=={'upper','sole','sole_seal','heel_side_label'},mounted.keys()
 upper=mounted['upper'];su=upper.modifiers.new('Smooth actual footwear high-poly loft','SUBSURF');su.levels=1;su.render_levels=2
 # Correct negative mirror normals for left object via BMesh recalculation if needed; normals derived by eval.
 fc=toe_patch(upper,tag,col);ut=tree(upper);at=tree(old_ankle)
 def front(x,z,off=0):
  hits=[]
  for tr in (ut,at):
   p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
   if p is not None:hits.append(p)
  return min(hits,key=lambda p:p.y)+Vector((0,-off,0)) if hits else None
 cx=sg*.09;V=[];F=[];N=31;bounds=[]
 for z,w in [(-1.254,.023),(-1.266,.025),(-1.278,.027),(-1.292,.027),(-1.307,.028),(-1.323,.028),(-1.338,.024),(-1.349,.018)]:
  row=[front(cx+float(dx),z,.0039) for dx in np.linspace(-w,w,N)]
  if any(p is None for p in row):continue
  i=len(V);V+=row;bounds.append((row[0],row[-1]))
  if i:
   for j in range(N-1):F.append([i-N+j,i-N+j+1,i+j+1,i+j])
 assert len(F)>100,tag
 mesh(tag+' V36 curved dark-red leather lace tongue fitted actual boot',V,F,red,col,.0022,.0006)
 for k in (0,1):tube(tag+' V36 leather vamp edge seam '+str(k),[q[k] for q in bounds],.0008,dark,col)
 lacelevels=[-1.268,-1.283,-1.298,-1.312,-1.326,-1.339];count=0
 for j,z in enumerate(lacelevels):
  w=.020 if j<5 else .016
  a=front(cx-w,z,.008);b=front(cx+w,z,.008)
  if a is None or b is None:continue
  for k,p in enumerate((a,b)):
   disk(tag+' V36 visible gunmetal shoe eyelet '+str(j)+' '+str(k),p,.0029,.0016,steel,col)
   disk(tag+' V36 dark eyelet insert '+str(j)+' '+str(k),p+Vector((0,-.001,0)),.0016,.0008,dark,col)
  # Dark curved crossing bands. Mild stagger at alternate ends; exactly conformed along current upper.
  P=[]
  for i in range(35):
   t=i/34;x=cx-w+2*w*t
   p=front(x,z+(t-.5)*(.003 if j%2==0 else -.003),.0098)
   if p:P.append(p)
  if P:tube(tag+' V36 genuine black fitted lace '+str(j),P,.00145,black,col);count+=1
 # Curved side seams inspired by actual source side boot, separately visible as dark stitched exterior panel lines.
 def side_hit(sid,y,z,off):
  p,n,k,d=ut.ray_cast(Vector((cx+sid*.55,y,z)),Vector((-sid,0,0)))
  if p is None:return None
  return p+Vector((sid*off,0,0))
 for sid in (-1,1):
  for j,points in enumerate([
   [(-.087,-1.373),(-.066,-1.359),(-.040,-1.338),(-.015,-1.318)],
   [(-.045,-1.393),(-.015,-1.382),(.015,-1.365),(.035,-1.346)],
   [(.025,-1.389),(.046,-1.377),(.055,-1.358)]
  ]):
   P=[]
   for a,b in zip(points,points[1:]):
    for i in range(13):
     t=i/12;p=side_hit(sid,a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,.0020)
     if p is not None:P.append(p)
   if len(P)>4:tube(tag+' V36 fitted boot side seam '+str(sid)+' '+str(j),P,.00085,steel if j==1 else dark,col)
 # Round ornamental side accent at heel/ankle, actual old collar assembly remains.
 for sid in (-1,1):
  p,n,k,d=at.ray_cast(Vector((cx+sid*.5,-.004,-1.286)),Vector((-sid,0,0)))
  if p:
   q=p+Vector((sid*.004,0,0));axis=(sid,0,0)
   disk(tag+' V36 round ankle dark ornamental bezel '+str(sid),q,.014,.004,steel,col,axis)
   torus(tag+' V36 round red inset trim '+str(sid),q+Vector((sid*.0023,0,0)),.0113,.0016,glow,col,axis)
   disk(tag+' V36 round red optical ornament '+str(sid),q+Vector((sid*.0038,0,0)),.0076,.002,red,col,axis)
 stats[tag]={'reimported_actual_bob_mesh_parts':len(mounted),'toe_cap_actual_cropped_faces':fc,'vamp_rows':len(bounds),'new_fitted_black_laces':count}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'))
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v36-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v36.blend'),compress=True)
(R/'boot-study-v36.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
# Real footwear detail from source-like perspective, plus complete side view.
d=bpy.data.cameras.new('V36 footwear inspection camera');cam=bpy.data.objects.new('V36 footwear inspection camera',d);s.collection.objects.link(cam);cam.location=(.52,-.72,-1.18);cam.rotation_euler=(Vector((0,-.025,-1.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.38
s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=850;s.cycles.samples=48;s.render.filepath=str(R/'v36-boot.png');bpy.ops.render.render(write_still=True)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 SIDE'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.render.filepath=str(R/'v36-side.png');bpy.ops.render.render(write_still=True)
