import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v137.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];hc=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Manual comparison of the user's stylized artwork with the actual V133 render: current lower face appears
# too compact relative to eye spacing, under-jaw too broad and chin too square. This is not a biometric fit.
# Coherent elongation of actual nose-to-chin facial surface, taper jaw and soften brow/outer eye angle.
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.024 or z<.024 or z>.211 or X>.09:return Vector()
 front=smooth((-.024-y)/.047);b=smooth((z-.024)/.026)
 # Move nose tip modestly lower and slightly forward; natural lower-lip fullness is reduced.
 nose=-.0030*G(z,.120,.017)*G(X,0,.017)
 lip=-.0032*G(z,.088,.016)*G(X,0,.034)
 chin=-.0066*G(z,.052,.022)*G(X,0,.044)
 dx=-math.copysign(.0031*G(z,.073,.041)*G(X,.039,.027)*smooth((X-.014)/.020),x)
 # More softly pointed lower jaw, not a sharply cut geometric wedge.
 dx+=-math.copysign(.0018*G(z,.047,.016)*G(X,.027,.015)*smooth(X/.013),x)
 dy=-.0009*G(z,.117,.016)*G(X,0,.012)+.00075*G(z,.080,.008)*G(X,0,.020)
 # Lower central inner brow and soften upturned outer eye corner. Eye globes are not moved.
 brow=-.00165*G(z,.183,.010)*G(X,.029,.020)
 outer=-.00115*G(z,.165,.008)*G(X,.055,.010)
 inner=.00025*G(z,.163,.007)*G(X,.018,.010)
 dz=b*(nose+lip+chin)+brow+outer+inner
 return Vector((dx,dy,dz))*front
def mod(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.000035:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000035:v.co=(*(inv@(p+d)),1);n+=1;mx=max(mx,d.length)
 return n,mx
main=mod(body);stats={}
for collection in (fc,hc):
 for o in collection.objects:
  if o.hide_render or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','eyelid','cheek','loose side','curved loose flyaway')):continue
  n,m=mod(o)
  if n:stats[o.name]=n
assert main[0]>600 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v138-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v138.blend'),compress=True)
(R/'lower-face-proportion-study-v138.json').write_text(json.dumps({'actual_organic_face_vertices':main[0],'max_mm':main[1]*1000,'actual_associated_geometry_points':stats,'eye_globes_preserved':True,'manual_artistic_comparison_not_exact_3D_scan':True,'draft_not_accepted':True},indent=2))
