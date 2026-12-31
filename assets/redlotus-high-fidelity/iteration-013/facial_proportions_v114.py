import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v113.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];head=bpy.data.collections['03 Round headphones and crown decorative cables']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
# Manual source-art visual comparison against exact V99 frontal geometry. Normalize by the visible artistic eye spacing,
# not a biometric scan. Source lower face is slightly shorter and narrows more at chin. Test larger coherent correction
# than previous microfields while keeping actual globes, eyelid corners and existing mesh topology intact.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.020 or z<.019 or z>.194 or X>.095:return Vector()
 w=smooth((-.020-y)/.051)
 # Lower-face taper and gently shorter chin. Avoid reducing actual neck width or deleting its geometry.
 jaw=g(z,.065,.038)*g(X,.046,.023)*smooth((X-.020)/.027)
 dx=-math.copysign(.0036*jaw,x)
 chin=.0057*g(z,.045,.022)*g(X,0,.031)
 # Nose tip/alar base and lips sit a little closer to eye line in source, with soft transition.
 nose=.0023*g(z,.116,.012)*g(X,0,.018)
 lip=.0025*g(z,.088,.014)*g(X,0,.027)
 noseWidth=-math.copysign(.0011*g(z,.113,.015)*g(X,.013,.009)*smooth(X/.006),x)
 # Source cheek plane catches side light at higher cheekbone, not enlarged entire face.
 dy=-.00075*g(z,.141,.016)*g(X,.043,.012)+.0005*g(z,.101,.018)*g(X,.034,.014)
 return Vector((dx+noseWidth,dy,chin+nose+lip))*w
def mesh(o):
 inv=o.matrix_world.inverted();cnt=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.000035:v.co=inv@(p+d);cnt+=1;mx=max(mx,d.length)
 o.data.update();return cnt,mx
main=mesh(body);stats={};seen=set()
for col in (face,hair,head):
 for o in col.objects:
  if o.hide_render or o.name=='Separate organic eyes' or o in seen or o.type not in ('MESH','CURVE'):continue
  if not any(k in o.name.lower() for k in ('cheek','brow','lash','eyelid','forelock','swept forehead','side hair','side strand','v69 real curved')):continue
  seen.add(o)
  if o.type=='MESH':
   n,d=mesh(o)
   if n:stats[o.name]=n
  else:
   inv=o.matrix_world.inverted();cnt=0
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);d=field(p)
     if d.length>.000035:v.co=(*(inv@(p+d)),1);cnt+=1
   if cnt:stats[o.name]=cnt
assert main[0]>300 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v114-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v114.blend'),compress=True)
(R/'facial-proportions-study-v114.json').write_text(json.dumps({'actual_face_vertices_changed':main[0],'maximum_displacement_mm':main[1]*1000,'actual_associated_geometry_points':stats,'eye_globes_unchanged':True,'manual_source_art_comparison_not_scan':True,'draft_not_accepted':True},indent=2))
