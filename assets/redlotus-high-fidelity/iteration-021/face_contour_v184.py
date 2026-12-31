import bpy,json,math
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v183.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
def g(v,c,w):return math.exp(-((v-c)/w)**2)
def sm(v):v=max(0,min(1,v));return v*v*(3-2*v)
# Hand-art-directed fictional character comparison: source has a more tapered,
# softly rounded lower jaw, fuller lower lip and less severe mouth corners.
# Apply coherent surface deformations to the existing actual organic mesh.
# No reference pixels, biometric pipeline, face texture or head replacement.
def field(p):
 x,y,z=p;X=abs(x)
 if z<.057 or z>.158 or y>-.005:return Vector()
 a=sm((-.005-y)/.05)*sm((z-.057)/.018)*sm((.158-z)/.016)
 jaw=-math.copysign(.0034*g(z,.105,.031)*sm((X-.025)/.026),x)*a
 # Preserve actual chin centre, but smooth the transition at the sides.
 dz=.0008*g(z,.078,.012)*g(X,.036,.015)*a
 # Lower lip projection and rounded corners, concentrated close to the actual anterior mouth.
 front=sm((-.095-y)/.018)
 dy=-.00115*g(z,.103,.008)*g(X,0,.020)*front
 dy+=.00042*g(z,.110,.005)*g(X,.023,.010)*front
 dz+=.00065*g(z,.110,.007)*g(X,.022,.008)*front
 # Local cheek contour is rounded, not a drastic global head squash.
 dy-=.0008*g(z,.137,.010)*g(X,.055,.015)*a
 return Vector((jaw,dy,dz))
def change(o):
 M=o.matrix_world;I=M.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=M@v.co;d=field(p)
  if d.length<.000025:continue
  v.co=I@(p+d);n+=1;mx=max(mx,d.length)
 o.data.update();return n,mx
n,mx=change(body);orn={}
for o in fc.objects:
 if o.type=='MESH' and 'cheek inlay' in o.name:
  k,d=change(o);orn[o.name]=k
assert n>500 and mx<.004
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v184-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v184.blend'),compress=True)
(R/'face-contour-study-v184.json').write_text(json.dumps({'actual_face_vertices':n,'maximum_actual_displacement_mm':mx*1000,'actual_attached_cheek_parts':orn,'eye_globes_and_brows_unchanged':True,'manual_fictional_art_direction_no_source_pixels':True,'draft_not_accepted':True},indent=2))
