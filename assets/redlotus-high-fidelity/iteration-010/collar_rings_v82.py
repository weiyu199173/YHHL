import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v80.blend'));s=bpy.context.scene;col=bpy.data.collections['04 Neck collar and circular ornaments'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def ctr(o):return sum((o.matrix_world@Vector(q) for q in o.bound_box),Vector())/8
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r,m):
 x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return x
steel=mat('V82 warm satin silver collar ornament',(.61,.59,.53),.30,.88);dark=mat('V82 black graphite collar ring surround',(.025,.030,.038),.43,.46);silver=mat('V82 narrow bright steel collar inset',(.38,.47,.53),.30,.87);teal=mat('V82 dark blue cosmetic center',(.028,.071,.083),.34,.38)
def put(o,n,m):
 o.name=n
 for c in tuple(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m)
 o.rotation_euler=Vector((0,-1,0)).to_track_quat('Z','Y').to_euler()
 return o
def disk(n,p,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=p);o=put(bpy.context.object,n,m);be=o.modifiers.new('fine edge','BEVEL');be.width=.0004;be.segments=3;return o
def torus(n,p,r,k,m):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=p,major_radius=r,minor_radius=k);return put(bpy.context.object,n,m)
old=[o for o in s.objects if not o.hide_render and o.name.startswith('Collar fine concentric brushed ornament')]
assert len(old)==3
positions=sorted((ctr(o) for o in old),key=lambda p:p.z,reverse=True)
pan=next(o for o in s.objects if not o.hide_render and o.type=='MESH' and 'Independent twin-circular collar | center_panel' in o.name);tr=tree(pan)
hidden=[]
for o in list(s.objects):
 if not o.hide_render and o.name.startswith(('Collar fine concentric brushed ornament','Collar dark inner concentric ornament','Collar small dark center')):
  hide(o);hidden.append(o.name)
stats=[]
for i,P in enumerate(positions):
 p,n,k,d=tr.ray_cast(Vector((0,-1,P.z)),Vector((0,1,0)))
 if p is None:raise RuntimeError('real collar surface unavailable')
 r=[.0055,.0077,.0060][i];p+=Vector((0,-.0015,0))
 disk('V82 collar decorative graphite base '+str(i),p,r+.0017,.0018,dark)
 torus('V82 collar decorative outside bright ring '+str(i),p+Vector((0,-.0015,0)),r,.00095,steel)
 torus('V82 inner dark recess edging '+str(i),p+Vector((0,-.0020,0)),r*.72,.00065,dark)
 torus('V82 actual bright smaller concentric ring '+str(i),p+Vector((0,-.0024,0)),r*.51,.00054,silver)
 disk('V82 dark ornamental center '+str(i),p+Vector((0,-.0025,0)),r*.35,.0017,teal)
 stats.append({'world_surface_point':list(p),'outer_radius_mm':r*1000,'independent_meshes':5})
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v82-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v82.blend'),compress=True)
(R/'collar-rings-study-v82.json').write_text(json.dumps({'old_rings_hidden':hidden,'new_groups':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V82 actual collar close inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.15,-.80,.06);cam.rotation_euler=(Vector((0,-.01,-.025))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.37;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=900;s.cycles.samples=30;s.render.filepath=str(R/'v82-collar.png');bpy.ops.render.render(write_still=True)
