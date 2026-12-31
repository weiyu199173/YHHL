import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v38.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
random.seed(3939)
# Earlier sculpted locks had an overly regular rope-like appearance. Preserve each guide and its existing real filaments;
# slim the inside sculpted volume, replace obvious cord sheen with many distinct fine paths with independently varied lengths.
thinned=[]
for o in col.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V22 independently swept asymmetric wave','V17 separated swept forehead lock')):continue
 if len(o.data.vertices)%16:continue
 V=o.data.vertices;K=16;factor=.43 if 'V25' in o.name else (.48 if 'ponytail' in o.name else .56)
 for j in range(len(V)//16):
  c=sum((V[j*K+i].co for i in range(K)),Vector())/K
  for i in range(K):
   v=V[j*K+i];v.co=c+(v.co-c)*factor
 thinned.append(o.name)
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.44;return m
mats=[mat('V39 independently shaded wine-brown hair strand '+str(i),c,r) for i,(c,r) in enumerate([
 ((.018,.0035,.0078),.35),((.028,.0059,.012),.32),((.042,.008,.018),.33),((.060,.014,.028),.32),((.083,.022,.043),.34),((.015,.003,.006),.40)])]
# True anatomical back surface sampled once, used for every loose strand to prevent intersections with body.
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
xs=np.linspace(-.10,.10,81);zs=np.linspace(-.22,.29,170);grid=np.zeros((len(xs),len(zs)))
for i,x in enumerate(xs):
 for j,z in enumerate(zs):
  p,n,k,d=bt.ray_cast(Vector((float(x),1,float(z))),Vector((0,-1,0)));grid[i,j]=p.y if p is not None else .04
def back(x,z):
 i=np.clip((x-xs[0])/(xs[1]-xs[0]),0,len(xs)-1.0001);j=np.clip((z-zs[0])/(zs[1]-zs[0]),0,len(zs)-1.0001);a,b=int(i),int(j);u,v=i-a,j-b
 return (1-u)*(1-v)*grid[a,b]+u*(1-v)*grid[a+1,b]+(1-u)*v*grid[a,b+1]+u*v*grid[a+1,b+1]
def newcurve(name,r=.000027):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=0
 for m in mats:cu.materials.append(m)
 return cu
def add(cu,pts,ri):
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.choices(range(len(mats)),weights=[4,4,3,1.5,.45,3])[0]
 for j,(v,p) in enumerate(zip(sp.points,pts)):
  t=j/(len(pts)-1);v.co=(*p,1);v.radius=max(.055,ri*(.46+.54*math.sin(math.pi*min(1,t*1.9))**.5)*(1-.92*t**4))
def link(cu):
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o);return o
total=0
# 24 coherent but heterogeneous path families; each hair varies in phase, length, depth and amplitude. 
# Longer high ponytail is broad through the shoulder area; tips are not all in one straight row.
for k in range(24):
 cu=newcurve('V39 independent rear wave fibers family %02d'%k,.0000275)
 bias=(k-11.5)/11.5;basephase=.63*k
 for i in range(235):
  ph=basephase+random.uniform(-.65,.65);phi=random.uniform(0,math.tau)
  rootx=bias*.015+random.uniform(-.006,.006);rooty=.070+random.uniform(.001,.014);rootz=.280+random.uniform(-.007,.009)
  length=.424+random.uniform(-.032,.028)+.016*math.sin(basephase)
  xoff=bias*.047+random.uniform(-.012,.012);amp=random.uniform(.011,.020)
  yoff=random.uniform(-.009,.011);pts=[]
  for j in range(51):
   t=j/50;wave=math.sin(math.pi*t)**.72
   x=rootx+xoff*wave+amp*math.sin(math.tau*1.10*t+ph)*wave+.006*math.sin(math.tau*2.5*t+phi)*wave
   z=rootz-length*t+.0028*math.sin(phi+math.tau*t)*wave
   y=rooty+.055*math.sin(math.pi*.82*t)+yoff*wave+.009*math.sin(math.tau*1.42*t+ph)*wave
   if z<.18:y=max(y,back(x,z)+(.019 if z>.0 else .034)+.0015*wave)
   pts.append((float(x),float(y),float(z)))
  add(cu,pts,random.uniform(.68,1.13));total+=1
 link(cu)
# More fine loose foreground filaments from actual previous anatomical front path splines, not synthetic image painting.
existing=[o for o in col.objects if o.type=='CURVE' and not o.hide_render and (o.name.startswith('V22 independently swept asymmetric wave') or o.name.startswith('V17 separated swept forehead lock'))]
frontn=0
for k,o in enumerate(existing):
 if len(o.data.splines)<10:continue
 cu=newcurve('V39 distinct fine forelock strands %02d'%k,.000025)
 for i in range(150):
  q=o.data.splines[(i*13)%len(o.data.splines)];N=len(q.points);off=Vector((random.uniform(-.004,.004),random.uniform(-.0025,.0018),random.uniform(-.003,.003)));phase=random.uniform(0,math.tau);pts=[]
  for j,p in enumerate(q.points):
   t=j/(N-1);qv=Vector(p.co[:3])+off*math.sin(math.pi*t)+Vector((.0015*math.sin(phase+math.tau*1.3*t)*math.sin(math.pi*t),-.0005*math.sin(math.pi*t),.0014*math.cos(phase+t*math.tau)*math.sin(math.pi*t)));pts.append(qv)
  if len(pts)>6:add(cu,pts,random.uniform(.7,1.1));frontn+=1
 link(cu)
# Retain the organic scalp and independent adornments; no private texture projected.
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v39-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v39.blend'),compress=True)
(R/'hair-study-v39.json').write_text(json.dumps({'existing_coherent_core_volumes_thinned':len(thinned),'new_independent_rear_paths':total,'new_distinct_front_paths':frontn,'rear_anatomical_surface_samples':len(xs)*len(zs),'draft_not_accepted':True},indent=2))
# Rear close-up verifies actual strand structure against the source rather than relying on geometry counts.
d=bpy.data.cameras.new('V39 hair actual rear inspection');cam=bpy.data.objects.new('V39 hair actual rear inspection',d);s.collection.objects.link(cam);cam.location=(.07,1.2,.17);cam.rotation_euler=(Vector((0,.05,.08))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.60;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1050;s.cycles.samples=48;s.render.filepath=str(R/'v39-hair-back.png');bpy.ops.render.render(write_still=True)
# Re-render the corrected footwear after the earlier parallel V37 test was killed by memory, same current geometry.
cam.location=(.80,-.70,-1.10);cam.rotation_euler=(Vector((0,-.025,-1.226))-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=.49;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=40;s.render.filepath=str(R/'v39-boot.png');bpy.ops.render.render(write_still=True)
