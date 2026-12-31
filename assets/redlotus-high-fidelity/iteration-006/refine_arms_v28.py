import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v27.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
col=bpy.data.collections.new('V28 detachable red shoulder faces, articulated visual elbow jewelry and armored glove details');s.collection.children.link(col)
def mat(n,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
silver=mat('V28 satin bright shoulder frame',(.57,.63,.69),.25,.91);steel=mat('V28 graphite metal chamfer',(.16,.19,.23),.31,.88);dark=mat('V28 black ceramic forearm inset',(.022,.026,.032),.33,.64);red=mat('V28 dark lacquer separate shell',(.43,.014,.026),.24,.56);glow=mat('V28 fine red visual tint',(.90,.006,.014),.25,.10,2.4)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def mesh(n,V,F,m,thick=.0025):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Detachable actual panel thickness','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('Softened precision chamfer','BEVEL');be.width=min(thick*.26,.0008);be.segments=3
 return o
def tube(n,P,r,m,cyclic=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyclic
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Soft rim','BEVEL');be.width=min(d*.22,.0007);be.segments=4;return o
def box(n,p,size,m,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Small radius','BEVEL');be.width=min(size)*.22;be.segments=4;o.modifiers.new('Normal','WEIGHTED_NORMAL');return o
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def mount(path,name,Mx):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/path));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new(name);s.collection.children.link(cl);count=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Mx@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  cl.objects.link(o);count+=1
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 return count
bt=tree(body)
def surface(tr,sg,side,x,z,off):
 p,n,k,d=tr.ray_cast(Vector((sg*x,side*.8,z)),Vector((0,-side,0)))
 return None if p is None else p+Vector((0,side*off,0))
def adaptive_patch(n,tr,sg,side,zrows,xmin,xmax,ma,off=.002,thick=.002):
 V=[];F=[];N=31;bound=[];rows=0
 for z,low,high in zrows:
  xs=[float(x) for x in np.linspace(xmin,xmax,120) if surface(tr,sg,side,float(x),z,0) is not None]
  if len(xs)<8:continue
  a,b=min(xs),max(xs)
  P=[surface(tr,sg,side,float(x),z,off) for x in np.linspace(a+(b-a)*low,a+(b-a)*high,N)]
  if any(p is None for p in P):continue
  j=len(V);V+=P;bound.append((P[0],P[-1]));rows+=1
  if j:
   for k in range(N-1):F.append([j-N+k,j-N+k+1,j+k+1,j+k])
 if len(F)<30:return None,[],rows
 o=mesh(n,V,F,ma,thick)
 # ordered actual contour includes top and bottom rows, not only edges.
 # use explicit correct bottom list and avoid double full top row
 perimeter=V[:N]+[r[1] for r in bound[1:-1]]+V[-N:][::-1]+[r[0] for r in reversed(bound[1:-1])]
 return o,perimeter,rows
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 # Angular shoulder face, front and rear, conformed to actual red Bob lamella, separating bright border from shell.
 shoulder=next(o for o in s.objects if o.name.startswith(tag+' V20 detachable layered red shoulder | upper_scarlet'))
 tr=tree(shoulder);rows=[]
 for side in (-1,1):
  name=tag+' V28 fitted angular shoulder scarlet face '+str(side)
  o,P,num=adaptive_patch(name,tr,sg,side,[(-.033,.20,.73),(-.044,.12,.89),(-.056,.12,.93),(-.069,.15,.89),(-.080,.27,.74)],.145,.223,red,.0018,.0023)
  if o:tube(name+' precision curved silver border',P,.00125,silver,True)
  rows.append(num)
 # Elbow visual cap on actual side sleeve surface, directional placement based anatomical ray.
 p,n,k,d=bt.ray_cast(Vector((sg*.8,-.017,-.252)),Vector((-sg,0,0)))
 if p is None:raise RuntimeError('elbow surface missing')
 axis=Vector((sg*.76,-.64,.05)).normalized();p=p+axis*.0028
 Mx=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()
 mounted=mount('elbow-visual-v28.glb',tag+' V28 independent red elbow ornamental cap',Mx)
 assert mounted==8,mounted
 # Add actual shaped dark interior shell to broad silver forearm: bright outer edge remains, source has asymmetric black inlay.
 arm=next(o for o in s.objects if o.name.startswith(tag+' V20 separately mounted precision forearm overlay | outer_silv'))
 ft=tree(arm)
 Pname=tag+' V28 fitted front graphite forearm inset'
 o,P,num=adaptive_patch(Pname,ft,sg,-1,[(-.298,.10,.47),(-.323,.08,.55),(-.360,.08,.59),(-.410,.11,.61),(-.456,.10,.60),(-.497,.12,.55),(-.530,.18,.43)],.17,.33,dark,.0039,.0023)
 if o:tube(Pname+' chamfered dark silver border',P,.00085,steel,True)
 # Small diagonal silver collar at elbow-front from actual upper forearm surface, not a floating block.
 name=tag+' V28 separate slanted upper arm silver lip'
 o2,P2,num2=adaptive_patch(name,ft,sg,-1,[(-.281,.15,.80),(-.295,.11,.89),(-.310,.20,.77),(-.320,.33,.71)],.18,.32,silver,.0048,.003)
 if o2:tube(name+' graphite fitted edge',P2,.00085,steel,True)
 # Real crimson decorative inserts on actual dark front inlay; coherent hierarchy inside panel not random dots.
 if o:
  ot=tree(o)
  for i,z in enumerate([-.335,-.365,-.399,-.456,-.487]):
   avail=[float(x) for x in np.linspace(.18,.32,100) if surface(ot,sg,-1,float(x),z,0) is not None]
   if len(avail)>4:
    x=min(avail)+(max(avail)-min(avail))*.29;p=surface(ot,sg,-1,x,z,.0022)
    if p:
     if i in (0,4):disk(tag+' red optical decorative forearm detail '+str(i),p,.0026,.002,glow)
     else:box(tag+' small lacquered inset stripe '+str(i),p,(.004,.0017,.006),red,sg*.14)
 # Fitted front hand plate above the fingers, preserving individually modeled lateral glove shell.
 o,P,n3=adaptive_patch(tag+' V28 independent front glove dorsal scarlet shield',bt,sg,-1,[(-.575,.18,.82),(-.585,.13,.90),(-.597,.14,.91),(-.606,.18,.83),(-.617,.30,.67)],.225,.313,red,.0034,.0018)
 if o:tube(tag+' front dorsal gloved dark edge',P,.00075,steel,True)
 stats[tag]={'shoulder_face_rows':rows,'independent_bob_elbow_meshes':mounted,'forearm_inset_rows':num,'forearm_upper_lip_rows':num2,'front_glove_rows':n3}
# Black glove fabric, preserve individually fitted red geometry over it; front fingers should not look bare gray.
a=body.data.color_attributes['CostumeColor'];ncolor=0
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
for v in body.data.vertices:
 x,y,z=v.co
 if abs(x)>.222 and z<-.542 and z>-.70:
  w=smooth((abs(x)-.222)/.041)*smooth((-.542-z)/.025)
  c=Vector(a.data[v.index].color[:3]);q=Vector((.014,.017,.022));a.data[v.index].color=(*(c.lerp(q,w*.92)),1);ncolor+=1
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
cam=s.camera;cam.location=(0,-3.7,-.54);cam.rotation_euler=(Vector((0,0,-.54))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath=str(R/'v28-front.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v28.blend'),compress=True)
(R/'arms-study-v28.json').write_text(json.dumps({'new_own_objects':len(col.objects),'glove_color_points':ncolor,'side_stats':stats,'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
