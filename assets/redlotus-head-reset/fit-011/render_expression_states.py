import bpy,numpy as np,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path.cwd()/'fit-011';data=np.load(D/'V286-08-native-expression-states.npz');prev=np.load('fit-010/V285-gnm-12-neutral-identities.npz');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
with bpy.data.libraries.load(str(Path.cwd()/'fit-010/V285-gnm-independent-12-editable-heads.blend'),link=False)as(a,b):b.objects=['V285 GNM identity 08']
master=b.objects[0];s.collection.objects.link(master);master.name='V286 08 | editable native expression keys';master.location=Vector((0,0,0))
orig=master.data.copy();v0=prev['vertices'][7];basis=np.c_[v0[:,0],-v0[:,2],v0[:,1]].astype(np.float32)
a=np.empty(basis.size,np.float32);master.data.vertices.foreach_get('co',a);assert np.array_equal(a.reshape(-1,3),basis)
master.shape_key_add(name='Basis',from_mix=False);names=[str(x)for x in data['names']]
for label,v in zip(names[1:],data['vertices'][1:]):
 k=master.shape_key_add(name=label,from_mix=False);k.data.foreach_set('co',np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32).ravel());k.value=0
master.hide_render=True;master.hide_viewport=True
skinmask=np.zeros(len(v0),bool);skinmask[prev['group_skin_exterior']]=True;tri=prev['triangles'];tris=tri[skinmask[tri].all(1)]
bmat=bpy.data.materials.new('V286 independently posed brow fibers');bmat.use_nodes=True;p=bmat.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.038,.017,.013,1);p.inputs['Roughness'].default_value=.60
iris=bpy.data.materials.get('Iris chestnut')
if iris:iris.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.025,.013,.006,1)
for i,(label,v) in enumerate(zip(names,data['vertices'])):
 X=np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32);m=orig.copy();m.name='V286 '+label;m.vertices.foreach_set('co',X.ravel());m.update();o=bpy.data.objects.new(label,m);s.collection.objects.link(o)
 shift=Vector(((i%4-1.5)*.295,0,-(i//4-.5)*.38-.24));o.location=shift
 tree=BVHTree.FromPolygons([Vector(a)for a in X],tris.tolist(),all_triangles=True)
 # independently anchor the same deterministic brow pattern to each actual posed face.
 for side,group in [(1,'left_brow_region'),(-1,'right_brow_region')]:
  pts=X[prev['group_'+group]];lo,hi=np.min(np.abs(pts[:,0])),np.max(np.abs(pts[:,0]));zavg=pts[:,2].mean()
  cu=bpy.data.curves.new(label+f' brow {side:+}', 'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=.000075;cu.bevel_resolution=1;cu.materials.append(bmat);b=bpy.data.objects.new(cu.name,cu);s.collection.objects.link(b);b.location=shift;rng=np.random.default_rng(293+side)
  for j in range(330):
   t=(j+rng.random())/330;x=side*(lo+.006+(hi-lo-.008)*t);width=.0021*(1-.70*t);z=zavg+.006*math.sin(math.pi*t)-.003*t+rng.normal(0,width*.55);length=rng.uniform(.0021,.0044);path=[]
   for u in np.linspace(0,1,5):
    x1=x+side*length*u*.78;z1=z+length*(.85*(1-t)*u-.22*u*u);hit,n,_,_=tree.ray_cast(Vector((x1,-.45,z1)),Vector((0,1,0)),.7)
    if hit is None:break
    path.append(hit+n*(.00014+.00017*math.sin(math.pi*u)))
   if len(path)==5:
    sp=cu.splines.new('POLY');sp.points.add(4)
    for j,p in enumerate(path):sp.points[j].co=(*p,1);sp.points[j].radius=1-.85*j/4
world=bpy.data.worlds.new('Neutral charcoal');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.145,.16,1);world.node_tree.nodes['Background'].inputs[1].default_value=.24;s.world=world
def light(name,pos,power,size):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light('Soft key',(-.7,-1.8,1.8),77,1.6);light('Fill',(1.2,-1.4,.30),35,1.7);light('Rim',(0,.8,1.1),48,1.25)
cam=bpy.data.objects.new('Expression review camera',bpy.data.cameras.new('Expression review'));s.collection.objects.link(cam);s.camera=cam;cam.location=(0,-4,.018);cam.rotation_euler=(Vector((0,0,.018))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.25
s.view_settings.view_transform='AgX';s.view_settings.exposure=-.45;s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False;s.render.resolution_x=1740;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(D/'V286-08-seven-expression-actual-grid.png');bpy.ops.render.render(write_still=True)
# Remove append-only library metadata (all meshes and mats local).
for b in bpy.data.objects:assert b.library is None
for l in list(bpy.data.libraries):bpy.data.libraries.remove(l)
s.render.filepath='//render/';bpy.context.preferences.filepaths.save_version=0
f=D/'V286-08-actual-expression-shape-keys.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
proof={'identity':'08, original basis exact','states':names,'editable_keys':len(master.data.shape_keys.key_blocks),'vertices':len(master.data.vertices),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
json.dump(proof,open(D/'V286-native-expression-proof.json','w'),indent=2);print(proof,flush=True)
