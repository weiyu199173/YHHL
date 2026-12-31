import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v86.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];head=bpy.data.collections['03 Round headphones and crown decorative cables']
# Manual visual comparison of source closeup and actual V85 direct-front orthographic render. No external facial measurement.
# Compare approximately eye-span-normalized source and actual: source slightly more open eyes and tapered lower jaw;
# lip marginally lower, chin appears shorter; not exact scan, artwork itself is perspective dependent.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.018 or z<.027 or z>.212 or X>.095:return Vector()
 front=smooth((-.018-y)/.05)
 # Slightly open actual eyelid aperture with distinct upper/lower controls; leave actual eye globe and eye corners unchanged.
 ex=(X-.033)/.019;ez=z-.1655;lid=math.exp(-ex**4-(ez/.013)**4)
 dz=.0016*math.tanh(ez/.0045)*lid
 # Raise brows a small amount, then broader forehead region blends smoothly.
 brow=.00175*g(z,.186,.010)*g(X,.034,.022)
 # Reference's face lower jaw tapers more, especially at muscle plane between lower cheek and chin.
 jaw=g(z,.089,.030)*g(X,.048,.020)*smooth((X-.026)/.016)
 dx=-math.copysign(.0033*jaw,x)
 # Compress lower-face distance between mouth and chin, retaining central nose position.
 chin=.0042*g(z,.048,.013)*g(X,0,.032)
 lip=-.0020*g(z,.091,.010)*g(X,0,.027)
 # Small fullness in lower lip and fine cheekbone.
 dy=-.00060*g(z,.082,.007)*g(X,0,.018)-.00050*g(z,.143,.014)*g(X,.044,.011)
 return Vector((dx,dy,(dz+brow+chin+lip)))*front
def mesh(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.000035:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
 o.data.update();return n,mx*1000
main=mesh(body);attached={};done=set()
for col in (face,hair,head):
 for o in col.objects:
  if o.hide_render or o in done or o.type not in ('MESH','CURVE') or o.name=='Separate organic eyes':continue
  if not any(k in o.name.lower() for k in ('cheek','brow','lash','eyelid','forelock','swept forehead','side hair','side strand','v69 real curved')):continue
  done.add(o)
  if o.type=='MESH':
   n,mx=mesh(o)
   if n:attached[o.name]=n
  else:
   inv=o.matrix_world.inverted();n=0
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);d=field(p)
     if d.length>.000035:v.co=(*(inv@(p+d)),1);n+=1
   if n:attached[o.name]=n
# Align the existing lower waist ornament bezel missed by the earlier local collection filter.
bezel=s.objects['Lower spiral bezel'];med=s.objects['Lower central belt medallion']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
dz=center(med).z-center(bezel).z;M=bezel.matrix_world.copy();M.translation.z+=dz;bezel.matrix_world=M
bpy.context.view_layer.update();assert main[0]>200
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v87-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v87.blend'),compress=True)
(R/'face-manual-fit-study-v87.json').write_text(json.dumps({'actual_face_vertices':main[0],'max_local_displacement_mm':main[1],'attached_geometry_points':attached,'actual_waist_bezel_alignment_mm':dz*1000,'eye_globes_preserved':True,'method':'Approximate manual orthographic front-to-artwork visual proportion comparison, not exact 3D reconstruction or automated face detection.','draft_not_accepted':True},indent=2))
s.render.resolution_x=850;s.render.resolution_y=1250;s.cycles.samples=24;s.render.filepath=str(R/'v87-front-study.png');bpy.ops.render.render(write_still=True)
d=bpy.data.cameras.new('V87 frontal face actual inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=840;s.render.resolution_y=840;s.cycles.samples=30;s.render.filepath=str(R/'v87-frontal-face-study.png');bpy.ops.render.render(write_still=True)
