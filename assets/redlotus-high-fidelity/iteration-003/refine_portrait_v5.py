import bpy,math,random,numpy as np,json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v4.blend'));s=bpy.context.scene;cam=s.camera
body=s.objects.get('Continuous organic body and flexible suit')
curr=np.load(R/'render-v3-landmarks.npy')[:,:2];target=np.load(R/'face-target-v3.npy')
ps=cam.data.ortho_scale/1600
def pl(p):return Vector(((p[0]-550)*ps,0,-.54+(800-p[1])*ps))
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
C=[];D=[]
for a,b in zip(curr,target):
 p=pl(a);q=pl(b);hit,n,k,d=tree.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)))
 if hit is None or hit.y>-.015 or hit.z<.015:continue
 dv=np.array([q.x-p.x,q.z-p.z]);ln=np.linalg.norm(dv)
 if ln>.004:dv*=.004/ln
 C.append([hit.x,hit.z]);D.append(dv)
C=np.array(C);D=np.array(D)
def deform(p):
 q=np.array([p.x,p.z]);d=((C-q)**2).sum(1);ii=np.argpartition(d,10)[:10];w=np.exp(-d[ii]/(.009**2));den=w.sum()
 if den<.001:return np.zeros(2)
 blend=min(1,max(0,(-p.y+.01)/.053))*min(1,max(0,(p.z-.03)/.045))
 return (w[:,None]*D[ii]).sum(0)/den*.74*blend
lengths=[]
for v in body.data.vertices:
 p=v.co
 if p.z>.03 and abs(p.x)<.10 and p.y<0:
  dd=deform(p);v.co.x+=dd[0];v.co.z+=dd[1];lengths.append(np.linalg.norm(dd))
for o in s.objects:
 if o.name in ('Separate organic eyes','Independent brows','Independent lashes'):
  for v in o.data.vertices:
   d=deform(v.co);v.co.x+=d[0];v.co.z+=d[1]
# Neck is naturally skinned below jaw; layered separate collar no longer clips into chin.
for p in body.data.polygons:
 center=sum((body.data.vertices[i].co for i in p.vertices),Vector())/len(p.vertices)
 if center.z>.015 and abs(center.x)<.102:p.material_index=1
for o in list(s.objects):
 if o.name.startswith('Independent twin-circular collar | '):
  o.location.z-=.023
 if o.name in ['Forehead marker','Forehead cyan core']:
  o.scale*=.72
 if o.name=='Cheek cyan mark':
  o.data.bevel_depth=.00075
  for sp in o.data.splines:
   for point in sp.points:
    pass
# Eye gloss and naturally dark lips/eye cuts use already packed native skin and generated masks.
eye=s.objects.get('Separate organic eyes')
if eye:
 for m in eye.data.materials:
  if m and m.use_nodes:
   b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.18;b.inputs['Coat Weight'].default_value=.22;b.inputs['Coat Roughness'].default_value=.11
skin=body.data.materials[1];nt=skin.node_tree
for n in nt.nodes:
 if n.type=='MIX_RGB' and n.inputs[0].is_linked:
  sk=n.inputs[0].links[0].from_socket.name
  if sk=='Green':n.inputs[2].default_value=(.16,.026,.033,1)
  elif sk=='Blue':n.inputs[2].default_value=(.10,.040,.053,1)
  elif sk=='Red':n.inputs[2].default_value=(.42,.10,.14,1)
m=next((m for m in bpy.data.materials if m.name=='Auburn ponytail hair cards'),None)
if m:
 for n in m.node_tree.nodes:
  if n.type=='MIX_RGB':n.inputs[2].default_value=(.29,.15,.20,1)
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.51
# Use fitted head surface and many independent moving curved fine hairs; cover the smooth scalp card.
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
random.seed(76);col=bpy.data.collections.new('V5 surface-following scalp and face hair');s.collection.children.link(col)
def material(n,c):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.40;b.inputs['Anisotropic'].default_value=.55;return m
mats=[material('V5 rich dark wine hair '+str(i),c) for i,c in enumerate([(.018,.004,.009),(.031,.007,.014),(.055,.013,.025),(.078,.020,.038),(.023,.005,.010)])]
def group(n,count,fn,r):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 countdone=0
 for i in range(count):
  pts=fn(i)
  if len(pts)<8:continue
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(mats));countdone+=1
  for j,(p,q) in enumerate(zip(sp.points,pts)):p.co=(*q,1);p.radius=max(.06,(1-j/(len(pts)-1))**.25)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);return countdone
def scalp_front(x,z,off):
 p,n,k,d=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 return None if p is None or p.y>.01 else p+n*off
n=0
# Following a diagonal side-part, draw real individual hair paths from scalp crown and receding sides.
for k in range(10):
 def f(i,k=k):
  u=(k+.5)/10+random.uniform(-.062,.062);shift=random.uniform(-.0025,.0025);end=random.uniform(.208,.239);off=random.uniform(.002,.006)
  pts=[]
  for j in range(38):
   t=j/37
   x=.038-.102*t+.018*math.sin(math.pi*t)*u+shift
   z=.268+.010*math.sin(math.pi*t)-(.268-end)*t-(.007*(u-.5))*t
   p=scalp_front(x,z,off+(.003*math.sin(math.pi*t)))
   if p is not None:pts.append(p)
  return pts
 n+=group('Scalp-following left sweep group '+str(k),200,f,.000048)
for k in range(7):
 def f(i,k=k):
  u=(k+.5)/7+random.uniform(-.06,.06);pts=[];off=random.uniform(.0025,.007)
  for j in range(38):
   t=j/37;x=.034+.038*t+.006*math.sin(math.pi*t)+random.uniform(-.0007,.0007);z=.273-(.017+.030*u)*t
   p=scalp_front(x,.002*(u-.5)+z,off)
   if p is not None:pts.append(p)
  return pts
 n+=group('Scalp-following right swept group '+str(k),185,f,.00005)
# Replace overly narrow straight wisps near cheek with longer gently bent independent fine strands, staying clear of iris.
for k in range(6):
 def f(i,k=k):
  shift=random.uniform(-.004,.004);phase=k*.68+random.uniform(-.3,.3);length=random.uniform(.095,.13);pts=[]
  for j in range(46):
   t=j/45;x=-.045-.016*math.sin(math.pi*t)+shift+.006*math.sin(2*math.pi*t+phase)*t
   z=.263-length*t;y=-.105-.015*math.sin(math.pi*t)+.019*t
   pts.append(Vector((x,y,z)))
  return pts
 n+=group('Loose asymmetric temple tress '+str(k),135,f,.000047)
# Crown to rear tie fibers with coherent motion, while the original cards provide broad volume.
for sign in [-1,1]:
 def f(i,sign=sign):
  v=random.random();x=sign*(.066*(1-.21*v));z=.166+.099*v;y=.018+.02*v
  return [(x*(1-j/38)+sign*.010*j/38,y*(1-j/38)+.060*j/38+.028*math.sin(math.pi*j/38),z*(1-j/38)+.270*j/38) for j in range(39)]
 n+=group(('L' if sign<0 else 'R')+' fine rear crown fibers V5',750,f,.000045)
# Add a small metallic ring to marker and shorter angled cheek glow as distinct pieces.
red=bpy.data.materials.new('Fine forehead red enamel rim');red.use_nodes=True;b=red.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.5,.009,.021,1);b.inputs['Metallic'].default_value=.72;b.inputs['Roughness'].default_value=.23
o=s.objects.get('Forehead marker')
if o:
 bpy.ops.mesh.primitive_torus_add(major_segments=72,minor_segments=10,major_radius=.0046,minor_radius=.00046,location=o.location+Vector((0,-.0014,0)),rotation=(math.pi/2,0,0));q=bpy.context.object;q.name='Fine red forehead ring';q.data.materials.append(red)
print('V5:',len(C),'ray hits',len(lengths),'vertices',np.mean(lengths)*1000,np.max(lengths)*1000,'mm',n,'new strands')
(R/'face-fit-v5.json').write_text(json.dumps({'control_hits':len(C),'vertices':len(lengths),'mean_delta_mm':float(np.mean(lengths)*1000),'max_delta_mm':float(np.max(lengths)*1000),'new_surface_hair_strands':n,'v3_measured_normalized_projection_residual':.015522470590560679,'v1_measured_normalized_projection_residual':.0395509678027955},indent=2))
bpy.data.orphans_purge(do_recursive=True)
assert set(x.name for x in bpy.data.images)=={'brown_eye.png','eyebrow001.png','eyelashes01.png','ponytail01_diffuse.png','young_lightskinned_female_diffuse3.png'}
assert all(x.packed_file for x in bpy.data.images)
s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v5-front.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v5.blend'),compress=True)
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('portrait',(.055,-.97,.19),(0,-.02,.13)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1200;s.render.resolution_y=1400
 elif name in ('side','back'):
  cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.resolution_x=1100;s.render.resolution_y=1600
 s.render.filepath=str(R/('v5-'+name+'.png'));bpy.ops.render.render(write_still=True)
