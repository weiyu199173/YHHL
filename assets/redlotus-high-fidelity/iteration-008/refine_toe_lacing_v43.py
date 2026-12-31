import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v42.blend'));s=bpy.context.scene;archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def warp(P,sg):
 p=Vector(P);w=smooth((-.103-p.y)/.043);cx=sg*.09;p.x=cx+(p.x-cx)*(1-.095*w)
 if p.z>-1.400:p.z=-1.400+(p.z+1.400)*(1-.17*w)
 return p
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def tube(n,P,r,m,c):
 if len(P)<8:return False
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);c.objects.link(o);cu.materials.append(m);return True
mat=bpy.data.materials.get('V37 dark laces');stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];moved=0
 # Source toe is subtly slimmer and flatter in front and side. All actual paired rigid boot surfaces follow the SAME local warp,
 # so the continuous toe and upper stay fitted; existing tongue/cuff remain unchanged except near the toe seam.
 for o in list(col.objects):
  if o.hide_render:continue
  if o.name.startswith(tag+' V37 actual black lace over red tongue'):hide(o);continue
  if not o.name.startswith(tag+' '):continue
  if not any(k in o.name for k in ('V36 new rounded boot | upper','V36 new rounded boot | sole','V36 continuous fitted real silver toe cap','V36 toe upper fitted dark seam','V36 fitted boot side seam','V37 densely conformed curved red lacing tongue','V37 tongue dark binding seam')):continue
  inv=o.matrix_world.inverted()
  if o.type=='MESH':
   for v in o.data.vertices:
    p=o.matrix_world@v.co;q=warp(p,sg)
    if (q-p).length>.00005:v.co=inv@q;moved+=1
   o.data.update()
  elif o.type=='CURVE':
   for sp in o.data.splines:
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);q=warp(p,sg)
     if (q-p).length>.00005:v.co=(*(inv@q),1);moved+=1
 bpy.context.view_layer.update()
 # Actual diagonally crossed black lacing on the evaluated red tongue surface, replacing the prior horizontal render.
 tongue=s.objects[tag+' V37 densely conformed curved red lacing tongue'];tt=tree(tongue);cx=sg*.09;levels=list(np.linspace(-1.334,-1.275,6));count=0
 for j in range(5):
  za,zb=levels[j],levels[j+1];wa=.018 if j==0 else .021;wb=.021
  for k in (-1,1):
   P=[]
   for i in range(41):
    t=i/40;x=cx+k*((1-t)*wa-t*wb);z=za*(1-t)+zb*t;p,n,fi,d=tt.ray_cast(Vector((x,-1,float(z))),Vector((0,1,0)))
    if p is not None:P.append(p+Vector((0,-(.0033 if k==1 else .0045),0)))
   count+=int(tube(tag+' V43 truly crossed fitted dark lace '+str(j)+' '+str(k),P,.0011,mat,col))
 stats[tag]={'actual_boot_mesh_or_curve_points_morphed':moved,'actual_crossing_lace_paths':count}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v43-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v43.blend'),compress=True)
(R/'toe-study-v43.json').write_text(json.dumps({'sides':stats,'source_style_toe_width_scale':.905,'source_style_height_scale':.83,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V43 footwear shape close');cam=bpy.data.objects.new('V43 footwear shape close',d);s.collection.objects.link(cam);cam.location=(.52,-.72,-1.18);cam.rotation_euler=(Vector((0,-.025,-1.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.38;s.camera=cam;s.render.resolution_x=800;s.render.resolution_y=800;s.cycles.samples=36;s.render.filepath=str(R/'v43-boot.png');bpy.ops.render.render(write_still=True)
