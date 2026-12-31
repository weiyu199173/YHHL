import bpy,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v5.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit');dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
# Refit neck shell to the real organic geometry, preserving the original Bob component in its own collection.
col=bpy.data.collections.new('V6 anatomically fitted layered collar');s.collection.children.link(col)
def mat(n,c,rough=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
leather=mat('Collar V6 organic dark flexible layered trim',(.021,.026,.032),.52,.12);metal=mat('Collar V6 satin graphite',(.056,.065,.077),.32,.64);steel=mat('Collar V6 fine silver edges',(.55,.60,.65),.28,.87);red=mat('Collar V6 scarlet ornamental rings',(.52,.009,.020),.23,.55);light=mat('Collar V6 red indicator',(.84,.004,.007),.23,.1,2.5)
# Neck radius is measured rather than guessing a cylinder.
def ring(z,offset=.004):
 P=[]
 for i in range(96):
  a=2*math.pi*i/96;d=Vector((math.cos(a),math.sin(a),0));p,n,k,di=tree.ray_cast(Vector((0,-.004,z)),d)
  if p is None:raise RuntimeError('Missing neck surface: '+str(z))
  P.append(p+d*offset)
 return P
# Restrict top to skin below actual jaw, avoids the visible cutting ring of v4 and exposed neck of v5.
zs=[-.048,-.028,-.012,.006,.018,.027]
V=sum([ring(z,.0048) for z in zs],[]);F=[]
for j in range(len(zs)-1):
 for i in range(96):a=j*96+i;b=j*96+(i+1)%96;F.append([a,b,b+96,a+96])
me=bpy.data.meshes.new('Anatomically fitted collar shell');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new('Actual rounded articulated collar shell',me);col.objects.link(o);me.materials.append(leather)
for p in me.polygons:p.use_smooth=True
so=o.modifiers.new('Real flexible shell thickness','SOLIDIFY');so.thickness=.0028;so.offset=0;be=o.modifiers.new('Rounded rim','BEVEL');be.width=.0015;be.segments=3
def curve(n,p,r,ma):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(p)-1);sp.use_cyclic_u=True
 for q,v in zip(p,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
for i,z in enumerate([-.044,-.027,-.013,.004,.018,.026]):
 curve('Separate neck structural ring '+str(i),ring(z,.006),.0016,steel if i==5 else metal)
# Shift preserved front ornamental collar elements upward from v5, but not the old shell/ribs; actual hardware remains modular.
for o in list(s.objects):
 if o.name.startswith('Independent twin-circular collar | '):
  if any(k in o.name for k in ['collar_body','upper_rims','collar_rib']):
   o.hide_render=True;o.hide_viewport=True
  else:
   o.location.z+=.017
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,ma,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,ma);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Machined edge','BEVEL');be.width=min(size)*.17;be.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,ma,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=put(bpy.context.object,n,ma);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine chamfer','BEVEL');be.width=min(d*.20,.001);be.segments=3;return o
# Small decorative central rings, per reference neck panel.
for z in [-.014,.003,.019]:
 p,n,k,d=tree.ray_cast(Vector((0,-1,z)),Vector((0,1,0)))
 if p is not None:
  p=p+Vector((0,-.014,0));disk('Central neck small graphite receptacle',p,.0055,.005,metal);disk('Central neck small silver inset',p+Vector((0,-.004,0)),.0035,.002,steel)
# Hair wisps near neck and temple remain independent, dark collar body covers underlying suit skin. 
s.render.filepath='//v6-front.png';s.cycles.samples=40;s.cycles.use_denoising=False
bpy.data.orphans_purge(do_recursive=True)
assert all(i.packed_file for i in bpy.data.images)
assert len(bpy.data.images)==5
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v6.blend'),compress=True)
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('portrait',(.08,-.97,.20),(0,-.02,.13)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54))]:
 cam=s.camera;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=900;s.render.resolution_y=1100;s.cycles.samples=28
 elif name in ('side','back'):
  cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.resolution_x=900;s.render.resolution_y=1300;s.cycles.samples=28
 s.render.filepath=str(R/('v6-'+name+'.png'));bpy.ops.render.render(write_still=True)
