import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v195.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
# Actual portrait V192 still looks fixed and severe compared with the softer direct look
# of the original fictional artwork. Use a coherent physical eyelid/inner brow/mouth-corner
# shape adjustment, not a source face texture, biometric alignment or eye replacement.
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(p):
 x,y,z=p;X=abs(x);d=Vector()
 if y>-.025:return d
 front=sm((-.025-y)/.045)
 if .140<z<.207 and .010<X<.076:
  # Relax the wide-open upper lids a little while maintaining the true eye globe and lash attachment.
  dz=-.0008*g(z,.167,.0062)*g(X,.036,.014)+.00032*g(z,.153,.0055)*g(X,.037,.013)
  # Ease inner-brow corrugation; taper to outer arch.
  dz+=.00130*g(z,.183,.0095)*g(X,.020,.011)-.00045*g(z,.188,.010)*g(X,.051,.012)
  d.z+=dz*front
 # Mildly relax mouth corners, no smile exaggerated.
 if .087<z<.119 and X<.035 and y<-.093:
  w=sm((-.093-y)/.016)*g(z,.103,.009)*g(X,.024,.007)
  d.z+=.00115*w;d.y+=.00035*w
 return d
def deform(o):
 M=o.matrix_world;I=M.inverted();n=0;mx=0
 def apply(p):
  nonlocal mx
  q=M@p;d=field(q)
  if d.length<.000025:return None
  mx=max(mx,d.length);return I@(q+d)
 if o.type=='MESH':
  for v in o.data.vertices:
   p=apply(v.co)
   if p is not None:v.co=p;n+=1
  o.data.update()
 elif o.type=='CURVE':
  for sp in o.data.splines:
   if sp.type=='BEZIER':
    for v in sp.bezier_points:
     p=apply(v.co)
     if p is not None:
      d=p-v.co;v.co=p;v.handle_left+=d;v.handle_right+=d;n+=1
   else:
    for v in sp.points:
     p=apply(Vector(v.co[:3]))
     if p is not None:v.co=(*p,v.co[3]);n+=1
 return n,mx
n,mx=deform(body);stats={}
for o in fc.all_objects:
 if o.hide_render or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('brow','lash','eyelid','wetline')):continue
 j,d=deform(o)
 if j:stats[o.name]=j
assert n>400 and mx<.003 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v196-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v196.blend'),compress=True)
(R/'softened-expression-study-v196.json').write_text(json.dumps({'actual_organic_face_vertices':n,'maximum_actual_displacement_mm':mx*1000,'actual_associated_brow_lash_points':stats,'original_eye_globes_unchanged':True,'all_native_uv_images_unchanged':True,'draft_not_accepted':True},indent=2))
