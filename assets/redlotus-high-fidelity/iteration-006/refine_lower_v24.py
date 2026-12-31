import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v23.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections.new('V24 reference-fitted lower costume geometry');s.collection.children.link(col)
def mat(n,c,r=.36,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
dark=mat('V24 black woven thigh harness',(.018,.020,.025),.55,.14);rubber=mat('V24 charcoal fabric shoe laces',(.012,.014,.016),.68)
silver=mat('V24 satin metallic seam and clasp',(.32,.37,.42),.31,.86);steel=mat('V24 dark gray metal inset',(.07,.085,.095),.35,.76)
red=mat('V24 oxblood layered knee cushion',(.30,.009,.020),.30,.45);deep=mat('V24 dark panel weave',(.025,.025,.031),.44,.25)
scarlet=mat('V24 red boot tongue',(.32,.013,.026),.40,.13);glow=mat('V24 vivid red optical ornament',(.94,.006,.010),.24,.10,4.8)
def mesh(n,V,F,m,thick=0,bevel=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if thick:
  so=o.modifiers.new('Independent panel wall thickness','SOLIDIFY');so.thickness=thick;so.offset=0
 if bevel:
  be=o.modifiers.new('Fine panel chamfer','BEVEL');be.width=bevel;be.segments=3
 return o
def tube(n,P,r,m,cyclic=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyclic
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Rounded edge','BEVEL');be.width=min(.0008,d*.25);be.segments=3;return o
def box(n,p,size,m,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 be=o.modifiers.new('Panel radius','BEVEL');be.width=min(size)*.22;be.segments=4;o.modifiers.new('Weighted normal','WEIGHTED_NORMAL');return o
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
bt=tree(body)
def front(x,z,off=.002,other=None):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 if other:
  a,nn,kk,dd=other.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if a is not None and (p is None or a.y<p.y):p=a
 return None if p is None else p+Vector((0,-off,0))
def sample(P,N=12):
 out=[]
 for a,b in zip(P,P[1:]):
  for j in range(N):
   t=j/N;out.append((a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t))
 return out+[P[-1]]
def conform(n,P,r,m,off=.003):
 return tube(n,[front(x,z,off) for x,z in sample(P)],r,m)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Source has red hips and side panels, with dark central tapered fabric section rather than horizontal black shorts.
attr=body.data.color_attributes['CostumeColor'];ncolored=0
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if -.73<z<-.47 and X<.185 and y<.034:
  # physically defined angled dark section boundary, not a source texture.
  boundary=-.654+.144*smooth(X/.151)
  redw=smooth((boundary-z)/.018)
  w=smooth((.034-y)/.061)*smooth((-.47-z)/.020)*smooth((z+.73)/.028)
  target=Vector((.34,.012,.024)) * redw+Vector((.021,.023,.029))*(1-redw)
  c=Vector(attr.data[v.index].color[:3]);attr.data[v.index].color=(*(c.lerp(target,w)),1);ncolored+=1
# New raised independent fitted angular front waistband panel attached to garment surface.
V=[];F=[];N=25
for i,(z,w) in enumerate([(-.489,.081),(-.512,.087),(-.544,.074),(-.575,.057),(-.601,.036),(-.622,.022)]):
 row=[front(float(x),z,.003) for x in np.linspace(-w,w,N)]
 if any(p is None for p in row):break
 j=len(V);V+=row
 if j:
  for k in range(N-1):F.append([j-N+k,j-N+k+1,j+k+1,j+k])
if F:mesh('V24 independent dark angled front waist panel',V,F,deep,.0026,.001)
# Preserve but hide old horizontal bands; new ring follows actual separate thigh anatomy at varying z.
for o in s.objects:
 if any(k in o.name for k in ('fitted thigh band 1','thigh band clasp 1')):o.hide_render=True;o.hide_viewport=True
stats={}
for sign,tag in [(1,'R'),(-1,'L')]:
 def radial(a,z,off):
  C=Vector((sign*.090,.0,z));d=Vector((sign*math.cos(a),math.sin(a),0));p,n,k,dist=bt.ray_cast(C,d)
  if p is None:return None
  # Reject a far unrelated intersection. Normal bands remain local to the limb.
  if dist>.144 or dist<.002:return None
  return p+d*off
 rows=[];M=144
 for i in range(M):
  a=math.tau*i/M;z=-.704+.040*math.cos(a)
  lo=radial(a,z-.0125,.0045);hi=radial(a,z+.0125,.0045)
  if lo is None or hi is None:raise RuntimeError(tag+' thigh band ray not local '+str(i))
  rows.append((lo,hi))
 V=[q for row in rows for q in row];F=[[2*i,2*((i+1)%M),2*((i+1)%M)+1,2*i+1] for i in range(M)]
 mesh(tag+' V24 nonhorizontal anatomical black thigh belt',V,F,dark,.004,.0012)
 for k in (0,1):tube(tag+' fine real belt binding edge '+str(k),[r[k]+Vector((0,-.0006,0)) for r in rows],.0008,steel,True)
 # Silver clasp follows the new slant on outer front. Extend anchored lower carrier to new diagonal band.
 p=radial(-.76,-.704+.040*math.cos(-.76),.010)
 if p:
  box(tag+' diagonal belt metallic clasp',p,(.027,.010,.024),steel,sign*.36)
  box(tag+' diagonal belt clasp bright narrow band',p+Vector((0,-.006,-.001)),(.023,.003,.009),silver,sign*.36)
 # Source's convergent triangular fine silver seam lines on the actual thigh front.
 for j,pts in enumerate([
  [(sign*.158,-.622),(sign*.138,-.680),(sign*.137,-.759),(sign*.112,-.830),(sign*.082,-.852)],
  [(sign*.162,-.721),(sign*.150,-.789),(sign*.127,-.826)],
  [(sign*.145,-.563),(sign*.124,-.605),(sign*.089,-.632)]
 ]):
  conform(tag+' fitted anatomical seam silver thread '+str(j),pts,.00095,silver,.0021)
 # Rigidly translate the complete existing knee layer assembly until central plate is visibly free from body clipping.
 # Measure actual plate vertex signed depth to body; only front half of plate samples count.
 o=s.objects[tag+' knee guard | face_plate'];P=[o.matrix_world@v.co for v in o.data.vertices]
 mid=(min(p.y for p in P)+max(p.y for p in P))/2;ds=[]
 for p in P:
  if p.y>mid:continue
  a=front(p.x,p.z,0)
  if a is not None:ds.append(p.y-a.y)
 shift=max(.004,min(.036,float(np.percentile(ds,99))+.005))
 for q in s.objects:
  if q.name.startswith(tag+' knee guard | '):q.location.y-=shift
 # Fitted bottom red shell layer visible between knee and shin, separate curved geometry.
 knee_x=sign*.084;V=[];F=[];N=31
 for z,w in [(-.955,.038),(-.966,.040),(-.979,.036),(-.990,.027),(-1.001,.019)]:
  row=[]
  for dx in np.linspace(-w,w,N):
   p=front(knee_x+float(dx),z,.009)
   if p is not None:row.append(p)
  if len(row)!=N:break
  i=len(V);V+=row
  if i:
   for k in range(N-1):F.append([i-N+k,i-N+k+1,i+k+1,i+k])
 if F:
  mesh(tag+' red under-knee shaped shell border',V,F,red,.003,.001)
  tube(tag+' silver pointed under knee trim',V[-N:],.0009,steel)
 # Lift genuine rigid front shin panel's lower extent so a true ankle tongue remains exposed.
 # Only visual panel, no motion/functional changes.
 altered=0
 for q in s.objects:
  if q.type!='MESH' or not q.name.startswith(tag+' shin guard | '):continue
  if q.name.split('| ')[-1] not in ('core','panel','central_bead','outer_side','ankle_cuff'):continue
  inv=q.matrix_world.inverted()
  for v in q.data.vertices:
   P=q.matrix_world@v.co
   if P.z< -1.13:
    P.z+=.055*smooth((-1.13-P.z)/.186);v.co=inv@P;altered+=1
 # Independent front boot tongue/real lace crossings using actual boot and underlying body front.
 boot=tree(s.objects[tag+' boot | upper']);cx=sign*.09
 V=[];F=[];N=25
 for z,w in [(-1.249,.028),(-1.268,.028),(-1.287,.029),(-1.307,.030),(-1.325,.031),(-1.342,.027)]:
  row=[front(cx+float(dx),z,.006,boot) for dx in np.linspace(-w,w,N)]
  if any(p is None for p in row):continue
  j=len(V);V+=row
  if j:
   for k in range(N-1):F.append([j-N+k,j-N+k+1,j+k+1,j+k])
 if F:mesh(tag+' independent red ankle tongue anatomical surface',V,F,scarlet,.003,.0008)
 # New metallic eyelets and dark horizontal cross lace strips at each actual row, leave the boot rigid below.
 lacelevels=[-1.268,-1.283,-1.298,-1.313,-1.328]
 count=0
 for j,z in enumerate(lacelevels):
  a=front(cx-.022,z,.011,boot);b=front(cx+.022,z,.011,boot)
  if a is None or b is None:continue
  disk(tag+' V24 real dark eyelet L '+str(j),a,.0036,.0026,steel);disk(tag+' V24 real dark eyelet R '+str(j),b,.0036,.0026,steel)
  # The physical lace bends across curved upper and crosses only inside ring.
  P=[]
  for i in range(31):
   t=i/30;x=cx-.022+.044*t;p=front(x,z+.0025*math.sin(math.pi*t),.0125,boot)
   if p is not None:P.append(p)
  if P:tube(tag+' real black crosswise boot lace '+str(j),P,.00185,rubber);count+=1
 # Strong visible red decorative side-lens near ankle, without changing any functional subsystem.
 for sg in (-1,1):
  p=Vector((cx+sg*.042,-.042,-1.267))
  disk(tag+' front ankle black indicator housing '+str(sg),p,.0062,.0043,steel,(0,-1,0));disk(tag+' vivid ankle red accent '+str(sg),p+Vector((0,-.003,0)),.0043,.0026,glow,(0,-1,0))
 stats[tag]={'knee_depth_shift_mm':round(shift*1000,2),'front_plate_sample_points':len(ds),'shin_vertices_reshaped':altered,'new_boot_laces':count,'fitted_thigh_ring_samples':M}
# Preserve every original component hidden for rollback; exact existing CC0 packed maps.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
cam=s.camera;cam.location=(0,-3.7,-.54);cam.rotation_euler=(Vector((0,0,-.54))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath=str(R/'v24-front.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v24.blend'),compress=True)
(R/'lower-study-v24.json').write_text(json.dumps({'color_points_changed':ncolored,'new_independent_objects':len(col.objects),'side_stats':stats,'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
