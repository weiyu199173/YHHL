import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v98.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections['01 Face, eyes & forehead ornament']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.035 or X>.085 or z<.060 or z>.202:return Vector()
 w=smooth((-.035-y)/.045)
 # Manual artistic proportion refinement: gently widen the lip contour toward source, enrich cheekbone plane,
 # preserve the outer contour and avoid exaggerated smile; slightly more intent at the inner brow.
 lip=g(z,.089,.014)*g(X,.021,.017)
 dx=.0020*math.copysign(lip*smooth(X/.009),x)
 dz=-.0007*g(z,.090,.008)*g(X,.022,.008)
 cheek=-.00075*g(z,.141,.014)*g(X,.045,.012)
 brow=-.00115*g(z,.184,.009)*g(X,.017,.012)
 return Vector((dx,cheek,dz+brow))*w
def mesh(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.000025:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
 o.data.update();return n,mx*1000
main=mesh(body);stats={}
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','cheek')):continue
 if o.type=='MESH':
  n,mx=mesh(o)
  if n:stats[o.name]=n
 else:
  inv=o.matrix_world.inverted();n=0
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000025:v.co=(*(inv@(p+d)),1);n+=1
  if n:stats[o.name]=n
# Direct actual procedural color parameters on native skin material; slightly red-brown instead of pink.
skin=body.data.materials[1];nt=skin.node_tree;count=0
for nd in nt.nodes:
 if nd.type!='MIX_RGB' or nd.blend_type!='MIX':continue
 c=nd.inputs[2].default_value
 if .19<c[0]<.31 and .035<c[1]<.10 and .045<c[2]<.11:
  nd.inputs[2].default_value=(c[0]*.87,c[1]*.78,c[2]*.78,1);count+=1
assert main[0]>100 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v99-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v99.blend'),compress=True)
(R/'mouth-brow-study-v99.json').write_text(json.dumps({'actual_face_vertices_changed':main[0],'max_displacement_mm':main[1],'actual_associated_geometry_points':stats,'adjusted_native_pigment_nodes':count,'eye_globes_unchanged':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V99 straight frontal face actual inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=840;s.render.resolution_y=840;s.cycles.samples=30;s.render.filepath=str(R/'v99-face.png');bpy.ops.render.render(write_still=True)
