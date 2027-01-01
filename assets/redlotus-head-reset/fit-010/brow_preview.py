import bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path.cwd()/'fit-010';d=np.load(D/'V285-gnm-12-neutral-identities.npz');s=bpy.context.scene
for o in s.objects:
 if o.type=='MESH':o.hide_render=True
 if o.type=='LIGHT':o.data.energy*=.22
s.world.node_tree.nodes['Background'].inputs[1].default_value=.24;s.view_settings.view_transform='AgX';s.view_settings.exposure=-.45
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.32;s.render.resolution_x=620;s.render.resolution_y=740;s.cycles.samples=48;s.cycles.use_denoising=False
material=bpy.data.materials.new('Independent chestnut brow groom');material.use_nodes=True;p=material.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.038,.017,.013,1);p.inputs['Roughness'].default_value=.58
for k in [4,8]:
 ob=bpy.data.objects[f'V285 GNM identity {k:02d}'];ob.hide_render=False;ob.location=(0,0,0)
 m=ob.data;v=np.array([v.co[:] for v in m.vertices]);tri=d['triangles'];skin=d['group_skin_exterior'];mask=np.zeros(len(v),bool);mask[skin]=True;tris=tri[mask[tri].all(1)]
 tree=BVHTree.FromPolygons([Vector(a)for a in v],tris.tolist(),all_triangles=True);rng=np.random.default_rng(285+k)
 brows=[]
 for side,group in [(1,'left_brow_region'),(-1,'right_brow_region')]:
  pts=v[d['group_'+group]];lo,hi=np.min(np.abs(pts[:,0])),np.max(np.abs(pts[:,0]));zavg=pts[:,2].mean()
  cu=bpy.data.curves.new(f'GNM {k:02d} brow {side:+}', 'CURVE');cu.dimensions='3D';cu.bevel_depth=.000073;cu.bevel_resolution=1;cu.resolution_u=2;cu.materials.append(material);b=bpy.data.objects.new(cu.name,cu);s.collection.objects.link(b);brows.append(b)
  for j in range(330):
   t=(j+rng.random())/330;x=side*(lo+.006+(hi-lo-.008)*t);width=(.0021*(1-.70*t));z=zavg+.006*math.sin(math.pi*t)-.003*t+rng.normal(0,width*.55)
   length=rng.uniform(.0021,.0044);pnts=[]
   for u in np.linspace(0,1,5):
    x1=x+side*length*u*.78;z1=z+length*(.85*(1-t)*u-.22*u*u);hit,n,i,dist=tree.ray_cast(Vector((x1,-.45,z1)),Vector((0,1,0)),.7)
    if hit is None:break
    pnts.append(hit+n*(.00014+.00017*math.sin(math.pi*u)))
   if len(pnts)==5:
    sp=cu.splines.new('POLY');sp.points.add(4)
    for j,p in enumerate(pnts):sp.points[j].co=(*p,1);sp.points[j].radius=1-.85*j/4
 t=Vector((0,-.014,float((v[:,2].min()+v[:,2].max())/2+.026)))
 for name,direction in [('front',(0,-1.5,0)),('three-quarter',(-.82,-1.5,0))]:
  c.location=t+Vector(direction);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'V285-candidate-{k:02d}-brows-{name}.png');bpy.ops.render.render(write_still=True)
 ob.hide_render=True
 for o in brows:o.hide_render=True
s.render.filepath='//render/';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'V285-gnm-independent-brow-study.blend'),compress=True)
print('BROW_DONE',flush=True)
