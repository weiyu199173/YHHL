import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v14.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V15 source-fitted modular collar, thigh carriers, gloves, boot toe and laces');s.collection.children.link(col)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
silver=mat('V15 satin silver fitted boot cap',(.55,.61,.68),.29,.86);dark=mat('V15 dark graphite flexible boot and gloves',(.020,.025,.032),.43,.32);red=mat('V15 scarlet lacquer separate glove shield',(.52,.012,.024),.26,.56);lace=mat('V15 red braided boot lace',(.38,.015,.028),.46,.05);steel=mat('V15 dark steel edge trim',(.18,.22,.27),.33,.83)
def worldtree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();v=[ev.matrix_world@q.co for q in me.vertices];f=[tuple(p.vertices) for p in me.polygons];b=BVHTree.FromPolygons(v,f,all_triangles=False);ev.to_mesh_clear();return b
# Anatomically relaxed thumb silhouette: move only the stretched thumb's inner-most hand vertices a small amount toward palm.
thumb_count=0
for o in [body]+[o for o in s.objects if o.name.startswith('Hidden anatomical source')]:
 if o.data.users>1:o.data=o.data.copy()
 for v in o.data.vertices:
  x,y,z=v.co
  if -.70<z<-.575 and .199<abs(x)<.246:
   w=smooth((.246-abs(x))/.040)*smooth((-.575-z)/.03)*smooth((z+.70)/.04)
   if w>0:v.co.x+=math.copysign(.017*w,x);v.co.y-=.004*w;thumb_count+=1
# Hide only superseded source parts; old versions remain in editable collections for rollback.
for o in list(s.objects):
 if o.name.startswith('Independent twin-circular collar | ornament_') or any(k in o.name.lower() for k in ('outer thigh segmented housing','outer thigh carrier','side thigh segmented housing','scarlet thigh inlay','lateral round screw','red thigh cover','thigh detail pin')):
  o.hide_render=True;o.hide_viewport=True
 if any(k in o.name for k in ('geometric fitted dorsal glove red shield','smaller knuckle front red plate','dark trim around glove panel')):
  o.hide_render=True;o.hide_viewport=True
 if 'new boot silver sculpted toe shell' in o.name or 'silver toe black perimeter edge' in o.name:o.hide_render=True;o.hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get();bt=worldtree(body,dg)
def mount(path,name,matrix):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/path));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new(name);s.collection.children.link(cl)
 count=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=matrix@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  cl.objects.link(o);count+=1
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 return count
def T(p,scale=(1,1,1),quat=None):return Matrix.Translation(Vector(p))@(quat.to_matrix().to_4x4() if quat else Matrix.Identity(4))@Matrix.Diagonal((*scale,1))
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def tube(n,pts,r,m,cyclic=False):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.use_cyclic_u=cyclic
 for q,p in zip(sp.points,pts):q.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def mesh_patch(n,V,F,m,thick=.0022):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Separate shaped skin wall','SOLIDIFY');so.thickness=thick;so.offset=0;be=o.modifiers.new('Fine rounded edge','BEVEL');be.width=.0008;be.segments=3;return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine chamfer','BEVEL');be.width=min(d*.22,.0007);be.segments=3;return o
def torus(n,p,r,minor,m,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=12,location=p,major_radius=r,minor_radius=minor);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();return o
mounted=[];patches=[]
for sign,tag in [(1,'R'),(-1,'L')]:
 # collar pod is a true round independently built Bob GLB, inclined to match source.
 axis=Vector((sign*.29,-.91,.24)).normalized();p=(sign*.056,-.028,-.018)
 mounted.append((tag+' new collar',mount('neck-pod-v15.glb',tag+' V15 rounded layered ornamental collar pod',T(p,(.94,.94,.94),Vector((0,0,1)).rotation_difference(axis)))))
 # long tapered side thigh housing at actual lateral surface; use proper axis basis, not sheared deform.
 z=-.650;p,n,k,d=bt.ray_cast(Vector((sign*.8,-.009,z)),Vector((-sign,0,0)))
 if p is not None:
  p=p+Vector((sign*.003,0,0));B=Matrix(((0,0,sign),(sign,0,0),(0,1,0))).to_4x4()
  mounted.append((tag+' new thigh',mount('thigh-carrier-v15.glb',tag+' V15 fitted thigh decorative carrier',Matrix.Translation(p)@B)))
 # adaptive top silver boot cap from actual deformed V14 organic upper surface, independent of previous flattened patch.
 ub=s.objects.get(tag+' boot | upper')
 at=s.objects.get(tag+' boot | ankle_shell')
 if ub:
  dg=bpy.context.evaluated_depsgraph_get();tr=worldtree(ub,dg);atree=worldtree(at,dg) if at else tr
  # true world-space bounds and scan rows for observed toe surface, avoiding prior accidental oval.
  bb=[ub.matrix_world@Vector(v) for v in ub.bound_box];ymin=min(v.y for v in bb);ymax=-.077
  V=[];F=[];bounds=[];last=None;N=37
  for i,y in enumerate(np.linspace(ymin+.004,ymax,14)):
   xs=[]
   for x in np.linspace(sign*.09-.060,sign*.09+.060,121):
    pp,nn,k,d=tr.ray_cast(Vector((float(x),float(y),-1.0)),Vector((0,0,-1)))
    if pp is not None and pp.z>-1.42:xs.append(float(x))
   if len(xs)<10:continue
   xmin,xmax=min(xs),max(xs);w=xmax-xmin;t=i/13;frac=.045+.12*smooth((t-.69)/.31);row=[]
   for x in np.linspace(xmin+w*frac,xmax-w*frac,N):
    pp,nn,k,d=tr.ray_cast(Vector((float(x),float(y),-1.0)),Vector((0,0,-1)))
    if pp is None:break
    row.append(pp+nn*.0026)
   if len(row)!=N:continue
   i0=len(V);V+=row;bounds.append((row[0],row[-1]))
   if last is not None:
    for j in range(N-1):F.append([last+j,last+j+1,i0+j+1,i0+j])
   last=i0
  if F:
   mesh_patch(tag+' V15 adaptive genuine wide boot silver toe shell',V,F,silver,.0025)
   tube(tag+' V15 actual boot silver shell edge',[a for a,b in bounds]+[b for a,b in reversed(bounds)],.00125,dark,True)
   patches.append((tag+' toe mesh',len(F)))
  # actually fit upper crossing red laces to front-visible boot + ankle faces across current elongated boot.
  def bootfront(x,z,off=.003):
   pts=[]
   for tree in [tr,atree]:
    p,n,k,d=tree.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))
    if p is not None:pts.append(p)
   if pts:return min(pts,key=lambda p:p.y)+Vector((0,-off,0))
  for j,z in enumerate(np.linspace(-1.337,-1.258,5)):
   for sg in (-1,1):
    x=sign*.09+sg*.017;p=bootfront(x,float(z),.0035)
    if p:torus(tag+' V15 front boot lace ring',p,.00225,.00055,steel)
   if j<4:
    zz=z+.01975
    for sg in (-1,1):
     pts=[bootfront(sign*.09+sg*.017*(1-2*t),float(z+(zz-z)*t),.0052) for t in np.linspace(0,1,24)]
     tube(tag+' V15 braided cross lace %02d '%j+str(sg),pts,.00125,lace)
 # Correct actual glove plate geometry without floating lego blocks; adapt side cross sections to the present small hand.
 def side_at(y,z,minx=.22):
  p,n,k,d=bt.ray_cast(Vector((sign*.7,y,z)),Vector((-sign,0,0)))
  return p if p is not None and sign*p.x>minx else None
 V=[];F=[];last=None;bound=[];N=31
 for z in np.linspace(-.573,-.626,13):
  ys=[float(y) for y in np.linspace(-.12,.07,101) if side_at(float(y),float(z))]
  if len(ys)<6:continue
  yl,yr=min(ys),max(ys);row=[]
  for y in np.linspace(yl+(yr-yl)*.15,yl+(yr-yl)*.79,N):
   p=side_at(float(y),float(z))
   if not p:break
   row.append(p+Vector((sign*.0035,0,0)))
  if len(row)!=N:continue
  k=len(V);V+=row;bound.append((row[0],row[-1]))
  if last is not None:
   for j in range(N-1):F.append([last+j,last+j+1,k+j+1,k+j])
  last=k
 if F:mesh_patch(tag+' fitted curvature red dorsal glove plate V15',V,F,red,.0021);tube(tag+' glove black lower rounded edge',[a for a,b in bound]+[b for a,b in bound[::-1]],.0008,dark,True);patches.append((tag+' glove',len(F)))
 # Find individual finger surface bands after thumb relaxation. Each actual connected y span at a chosen z receives only a small fitted curved red plate.
 for j,z in enumerate([-.642,-.654,-.665]):
  ys=np.linspace(-.12,.07,141);runs=[];cur=[]
  for y in ys:
   p=side_at(float(y),z,.218)
   if p is not None:cur.append((float(y),p))
   elif cur:runs.append(cur);cur=[]
  if cur:runs.append(cur)
  for idx,run in enumerate(runs):
   if not 4<=len(run)<=32:continue
   yl,yh=run[0][0],run[-1][0];yc=(yl+yh)/2
   V=[];F=[];last=None
   for zz in np.linspace(z-.004,z+.004,5):
    row=[]
    for y in np.linspace(yc-(yh-yl)*.28,yc+(yh-yl)*.28,7):
     p=side_at(float(y),float(zz),.218)
     if p is None:break
     row.append(p+Vector((sign*.0017,0,0)))
    if len(row)!=7:continue
    k=len(V);V+=row
    if last is not None:
     for jj in range(6):F.append([last+jj,last+jj+1,k+jj+1,k+jj])
    last=k
   if F:mesh_patch(tag+' independent finger shell %s %s'%(j,idx),V,F,red,.0011);patches.append((tag+' finger %s %s'%(j,idx),len(F)))
# restore the known CC0 palette, no private images.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=40;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v15-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v15.blend'),compress=True)
(R/'components-study-v15.json').write_text(json.dumps({'mounted_independent_Bob_mesh_objects':mounted,'actual_surface_patches':patches,'thumb_edited_vertices':thumb_count,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=36
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v15-'+name+'.png'));bpy.ops.render.render(write_still=True)
