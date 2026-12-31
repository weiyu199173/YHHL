import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v25.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
# The close-up source vs actual V23 portrait was manually checked and also compared with 478 landmarks.
# On eye-span-normalized 2D projection, outer cheek/jaw widths were about 10-14% too narrow.
# Use a symmetric, smooth physical sculpt, rather than naively following perspective-biased individual points.
# Nose/lips/chin vertical changes are small and targeted; leave eye intercorner distance and aperture geometry intact.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def deform(P):
 x,y,z=P;X=abs(x)
 if z<.028 or z>.235 or X>.105 or y>.035:return Vector((0,0,0))
 front=smooth((.025-y)/.075)
 # widen cheek and lower jaw contour, primarily outside eyes and lips
 g=math.exp(-((z-.121)/.060)**2)*smooth((X-.023)/.040)
 eyeprotection=1-.90*math.exp(-((z-.164)/.013)**2-((X-.043)/.018)**2)
 width=.0082*g*eyeprotection*front
 # a broader, less pointed outer lower cheek, leaving chin center and nasal width unaffected
 width+=.0015*math.exp(-((z-.091)/.038)**2)*smooth((X-.031)/.020)*front
 dx=math.copysign(width,x)
 # vertical source-style lip / philtrum and chin distances, in metres, using smooth regions.
 lip=.00265*math.exp(-((z-.089)/.013)**2-((X)/.036)**4)
 nose=.00115*math.exp(-((z-.118)/.020)**2-((X)/.028)**4)
 chin=-.0026*math.exp(-((z-.055)/.012)**2-((X)/.030)**4)
 # subtle cheekbone contour in depth, not just scaling a silhouette.
 cheek=-.0013*math.exp(-((X-.048)/.017)**2-((z-.136)/.020)**2)*front
 dz=(lip+nose+chin)*front
 return Vector((dx,cheek,dz))
n=0;mx=0;total=0
for v in body.data.vertices:
 d=deform(v.co)
 if d.length>.00005:v.co+=d;n+=1;mx=max(mx,d.length);total+=d.length
# Preserve the actual independent eye, eyebrow and lash objects: move only the skin-associated positions with the same smooth field.
associated=0
for o in s.objects:
 if o.type=='MESH' and o.name in ('Independent brows','Independent lashes','Separate organic eyes'):
  for v in o.data.vertices:
   # eye shapes stay unchanged: the deformation is nearly zero in the protected eyeball zone.
   d=deform(v.co);v.co+=d
  associated+=1
 elif o.type=='MESH' and o.name.startswith('V17 true fitted continuous'):
  for v in o.data.vertices:v.co+=deform(v.co)
 elif o.type=='CURVE' and (any(k in o.name.lower() for k in ('eyelid','eyebrow','lash','cheek cyan','forehead fine lead','brow','front tapered','scalp-bound','swept asymmetric','swept forehead','asymmetric individual','swept root','flyaway'))):
  for sp in o.data.splines:
   for v in sp.points:
    p=Vector(v.co[:3]);q=deform(p);v.co=(*(p+q),1)
  associated+=1
# Rear sleeves' color correction is broadened into the actual visible upper-arm volume, preserving black inner flexure.
a=body.data.color_attributes['CostumeColor'];diff=0
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if .155<X<.30 and -.52<z<-.12 and y>-.03:
  weight=smooth((X-.155)/.035)*smooth((y+.03)/.060)*smooth((z+.52)/.035)*smooth((-.12-z)/.030)
  q=Vector((.30,.009,.020));c=Vector(a.data[v.index].color[:3]);a.data[v.index].color=(*(c.lerp(q,weight*.72)),1);diff+=1
# Return actual same portrait camera as V23 (no simulated image, no perspective-dependent deformation).
cam=s.camera;cam.location=(.065,-.96,.197);cam.rotation_euler=(Vector((0,-.025,.132))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6
s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath=str(R/'v26-portrait.png')
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v26.blend'),compress=True)
(R/'face-study-v26.json').write_text(json.dumps({'face_surface_vertices_changed':n,'max_shift_mm':mx*1000,'mean_shift_mm':total/max(n,1)*1000,'surface_associated_objects_updated':associated,'rear_sleeve_color_points':diff,'fit_limitations':'source is a concept image with different perspective; widths approximately measured in eye normalized projection, not a scan or acceptance','draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
