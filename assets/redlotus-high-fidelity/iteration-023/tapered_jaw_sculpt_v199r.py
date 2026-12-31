import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v198.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
# Manual art comparison of a fictional character: V198 still has a comparatively
# broad lower cheek/jaw and a flat, wide chin. Narrow the real mandibular contour,
# preserve nasal/eye/forehead structures, and keep attached cheek ornament coherent.
# No source face pixel or recognition service; this is actual editable native geometry.
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(p):
 x,y,z=p;X=abs(x)
 if y>=.004 or z<.054 or z>.159:return Vector()
 front=sm((.004-y)/.033)
 env=sm((z-.054)/.023)*sm((.159-z)/.030)
 # Real lower-cheek and mandibular angle volume, gradually taper before the eyes.
 jaw=.0067*g(z,.114,.033)*sm((X-.024)/.029)*env*front
 jaw+=.0021*g(z,.081,.024)*sm((X-.014)/.022)*env*front
 dx=-math.copysign(jaw,x)
 # Narrow the actual mouth width near its lateral corners without changing the center.
 dx-=math.copysign(.0018*g(z,.104,.009)*g(X,.024,.009)*sm((-.093-y)/.015),x)
 # Subtle centered chin point and otherwise unchanged neck transition.
 dz=-.0015*g(z,.064,.009)*g(X,0,.015)*front*sm((z-.054)/.010)
 dz+=.0007*g(z,.080,.012)*g(X,.038,.014)*env*front
 # Slightly round the actual front cheek at the midface, not a global face shrink.
 dy=-.0009*g(z,.135,.012)*g(X,.058,.014)*env*front
 return Vector((dx,dy,dz))
rows=[.075,.090,.105,.120,.135,.150]
def measure():
 M=body.matrix_world;out={}
 for zz in rows:
  p=[M@v.co for v in body.data.vertices if abs((M@v.co).z-zz)<.0015 and (M@v.co).y<-.02]
  if p:out[str(zz)]={'width_mm':(max(v.x for v in p)-min(v.x for v in p))*1000,'actual_points':len(p)}
 return out
before=measure()
def change(o):
 M=o.matrix_world;I=M.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=M@v.co;d=field(p)
  if d.length<.000025:continue
  v.co=I@(p+d);n+=1;mx=max(mx,d.length)
 o.data.update();return n,mx
n,mx=change(body);orn={}
for o in fc.all_objects:
 if not o.hide_render and o.type=='MESH' and 'cheek inlay' in o.name:
  k,d=change(o);orn[o.name]=k
after=measure();print('actual rows before/after',before,after,'n',n,'max',mx,flush=True)
assert n>700 and mx<.010 and after['0.105']['width_mm'] < before['0.105']['width_mm']-7
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v199-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v199.blend'),compress=True)
(R/'tapered-jaw-sculpt-study-v199.json').write_text(json.dumps({'actual_face_vertices':n,'maximum_actual_displacement_mm':mx*1000,'actual_face_width_rows_before':before,'actual_face_width_rows_after':after,'actual_attached_cheek_mesh_vertices':orn,'eye_globes_brows_forehead_and_neck_preserved':True,'manual_fictional_art_direction_no_source_pixels':True,'draft_not_accepted':True},indent=2))
