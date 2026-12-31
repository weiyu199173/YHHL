import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v6.blend'));s=bpy.context.scene
hair=s.objects.get('Auburn ponytail hair cards');body=s.objects.get('Continuous organic body and flexible suit');random.seed(412)
# Preserve original card geometry as a hidden source, reshape only tail below its gathered root, improve stereo silhouette.
base=hair.copy();base.data=hair.data.copy();base.name='Hidden original native CC0 card topology for future LOD';s.collection.objects.link(base);base.hide_render=True;base.hide_viewport=True
for v in hair.data.vertices:
 x,y,z=v.co
 if y>.065 and z<.205:
  t=max(0,min(1,(.205-z)/.40));w=math.sin(math.pi*t)**.7
  v.co.x=x*(1+.40*w)+.010*math.sin(2*math.pi*1.4*t)*w
  v.co.y=y+.009*math.sin(math.pi*t)+.005*math.sin(2*math.pi*t)
for m in hair.data.materials:
 if m and m.use_nodes:
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.65;b.inputs['Specular IOR Level'].default_value=.27
  for n in m.node_tree.nodes:
   if n.type=='MIX_RGB':n.inputs[2].default_value=(.24,.10,.15,1)
for o in list(s.objects):
 if o.name.startswith('Separate wavy hair lock'):bpy.data.objects.remove(o,do_unlink=True)
col=bpy.data.collections.new('V7 sculpted gathered root and full wavy locks');s.collection.children.link(col)
def mat(n,c,rough=.4,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if 'hair' in n.lower():b.inputs['Anisotropic'].default_value=.53
 return m
mats=[mat('V7 dark wine hair filament '+str(i),p,.42) for i,p in enumerate([(.019,.004,.010),(.032,.007,.018),(.050,.012,.030),(.083,.024,.045),(.029,.007,.016)])]
def group(name,n,guide,r):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 done=0
 for i in range(n):
  pts=guide(i)
  if len(pts)<8:continue
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(mats));done+=1
  for j,(q,p) in enumerate(zip(sp.points,pts)):q.co=(*p,1);q.radius=max(.07,(1-j/(len(pts)-1))**.27)
 ob=bpy.data.objects.new(name,cu);col.objects.link(ob);return done
# Twelve separated flowing locks outside the existing card surface (not hidden inside it),
# with independent wave phase, asymmetric taper, gathered root and a layered rear cross section.
count=0
for k in range(12):
 def guide(i,k=k):
  angle=random.uniform(0,math.tau);rr=math.sqrt(random.random());dx=.008*rr*math.cos(angle);dy=.007*rr*math.sin(angle)
  center=(k-5.5)*.0078;phi=k*.93+random.uniform(-.26,.26);length=random.uniform(.39,.48);amp=random.uniform(.012,.020)
  pts=[]
  for j in range(54):
   t=j/53;w=math.sin(math.pi*t)**.62
   x=(center+dx)*(.18+.82*w)+amp*math.sin(2*math.pi*1.45*t+phi)*w+.007*math.sin(math.pi*t)
   y=.102+.061*math.sin(math.pi*min(.87*t,1))+.010*math.sin(2*math.pi*1.8*t+phi)*w+dy*(.25+.75*w)+.009*(k%3)
   z=.262-length*t
   pts.append((x,y,z))
  return pts
 count+=group('V7 real long wavy lock '+str(k),335,guide,.000056)
# Back head surface actual ray sampling for curved fibers over visible card surfaces.
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(hair.evaluated_get(dg),dg)
for k in range(8):
 sign=-1 if k<4 else 1;kl=k%4
 def guide(i,sign=sign,kl=kl):
  u=random.uniform(-.004,.004);z0=.164+.022*kl+random.uniform(-.005,.005);x0=sign*(.063-.004*kl)+u;pts=[]
  for j in range(34):
   t=j/33;x=x0*(1-t)+(sign*.008+u*.3)*t;z=z0*(1-t)+(.258+.003*kl)*t
   p,n,q,d=tree.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
   if p is not None and p.y>.018:pts.append(p+Vector((0,.0035+.002*math.sin(math.pi*t),0)))
  return pts
 count+=group('V7 rear card following fine crown group '+str(k),240,guide,.000045)
# Blend hair where the tied base met the previous card shell with an independent fine wrapped hair tie.
def tube(n,p,r,ma):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(p)-1);sp.use_cyclic_u=True
 for q,v in zip(p,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
for j in range(3):
 pts=[(.012*math.cos(a),.105+.011*math.sin(a),.249-j*.003) for a in np.linspace(0,math.tau,64,endpoint=False)]
 tube('Separate dark crown tie wrap '+str(j),pts,.0019,mats[1])
# Extend only the new fitted collar upper part to the real neck just below the chin, not its old floating rectangle.
bodytree=BVHTree.FromObject(body.evaluated_get(dg),dg);leather=mat('V7 upper collar flexible graphite leather',(.019,.025,.032),.50,.16);metal=mat('V7 upper collar satin edge',(.25,.30,.35),.34,.7)
V=[];F=[];zs=[.025,.033,.041,.045]
for z in zs:
 ring=[]
 for i in range(96):
  a=math.tau*i/96;d=Vector((math.cos(a),math.sin(a),0));p,n,q,di=bodytree.ray_cast(Vector((0,-.004,z)),d)
  if p is None:raise RuntimeError('Upper collar ray missing')
  ring.append(p+d*.0042)
 V+=ring
for j in range(len(zs)-1):
 for i in range(96):a=j*96+i;b=j*96+(i+1)%96;F.append([a,b,b+96,a+96])
me=bpy.data.meshes.new('Upper fitted collar extension');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new('Upper fitted collar extension',me);col.objects.link(o);me.materials.append(leather)
for p in me.polygons:p.use_smooth=True
so=o.modifiers.new('Real wall thickness','SOLIDIFY');so.thickness=.0025;so.offset=0
tube('Upper collar edge around actual neck',V[-96:],.0015,metal)
print('V7 fine hair strands:',count)
(R/'hair-study-v7.json').write_text(json.dumps({'additional_individual_strands':count,'scope':'curved tail volume, scalp-following rear paths, upper collar extension'},indent=2))
s.cycles.use_denoising=False;s.cycles.samples=28;s.render.filepath='//v7-back.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v7.blend'),compress=True)
for name,loc,target in [('back',(0,3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('portrait',(.08,-.97,.20),(0,-.02,.13))]:
 cam=s.camera;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=900;s.render.resolution_y=1300
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_y=1100
 s.render.filepath=str(R/('v7-'+name+'.png'));bpy.ops.render.render(write_still=True)
