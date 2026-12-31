import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v53.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament']
# Artistic eyelid and brow pose study, based solely on actual current 3D geometry. No face recognition, private image projection or external computation.
eyes=s.objects['Separate organic eyes'];centers={}
for sign in [-1,1]:
 P=[eyes.matrix_world@v.co for v in eyes.data.vertices if sign*(eyes.matrix_world@v.co).x>0];assert P
 centers[sign]=Vector(tuple((min(q[i] for q in P)+max(q[i] for q in P))*.5 for i in range(3)))
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def field(p):
 x,y,z=p;S=1 if x>0 else -1;C=centers[S];X=abs(x)
 if y>-.024 or z<.065 or z>.218 or X>.092:return Vector()
 w=smooth((-.024-y)/.040)
 # Distinct local eyelid/brow field, preserve eye geometry. Narrow opening in mid-eye but leave corners.
 ex=(x-C.x)/.018;ez=z-C.z
 lid=math.exp(-ex**4-(ez/.014)**4)
 dz=-.00125*math.tanh(ez/.005)*lid
 brow=-.0013*math.exp(-((x-C.x)/.022)**4-((z-(C.z+.022))/.010)**2)
 # Give source-like softer nasal tip and side plane, avoiding pronounced sculpt discontinuity.
 nose=math.exp(-((z-.120)/.013)**2-(X/.017)**4)
 dx=math.copysign(.00110*nose*smooth(X/.007),x)
 dy=-.0008*math.exp(-((z-.120)/.010)**2-(X/.010)**2)
 # Slight cheek plane, avoid attached inlay at x~.057.
 dy-=.00055*math.exp(-((X-.040)/.012)**2-((z-.137)/.015)**2)
 return Vector((dx,dy,(dz+brow)))*w
def deformmesh(o):
 inv=o.matrix_world.inverted();count=0;maxd=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.000035:v.co=inv@(p+d);count+=1;maxd=max(maxd,d.length)
 return count,maxd
n,md=deformmesh(body);assert n>200
counts={}
# Eye globe remains unchanged; only surface-associated lashes and eyebrows move with face.
for o in face.objects:
 if o.hide_render:continue
 name=o.name.lower()
 if not any(k in name for k in ('brow','lash','eyelid')):continue
 if o.type=='MESH':
  nc,dm=deformmesh(o);counts[o.name]=nc
 elif o.type=='CURVE':
  inv=o.matrix_world.inverted();nc=0
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000035:v.co=(*(inv@(p+d)),1);nc+=1
  counts[o.name]=nc
# Adjust blush/lip mask strength out of doll-like satin makeup; existing licensed skin texture stays.
attr=body.data.color_attributes['MakeupMasksV11'];cnt=0
for v in body.data.vertices:
 x,y,z=v.co
 if z<.04 or y>-.024:continue
 c=attr.data[v.index].color
 if max(c[:3])>.0001:c[0]*=.82;c[1]*=.88;c[2]=min(.98,c[2]*1.12);cnt+=1
# Maintain physical surface detail while making specular less broad, especially lip and nose.
skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Specular IOR Level'].default_value=.32;b.inputs['Subsurface Weight'].default_value=.073
for nd in nt.nodes:
 if nd.type=='MIX_RGB' and nd.blend_type=='MIX':
  c=nd.inputs[2].default_value
  if abs(c[0]-.285)<.03 and c[1]<.10:nd.inputs[2].default_value=(.245,.064,.071,1)
  elif abs(c[0]-.092)<.03 and c[1]<.030:nd.inputs[2].default_value=(.111,.026,.032,1)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v54-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v54.blend'),compress=True)
(R/'face-planes-study-v54.json').write_text(json.dumps({'eye_mesh_centers_local_world':{str(k):list(v) for k,v in centers.items()},'changed_actual_face_vertices':n,'max_displacement_mm':md*1000,'associated_lash_brow_objects_changed':counts,'local_makeup_mask_points':cnt,'eye_globe_preserved':True,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.render.filepath=str(R/'v54-portrait.png');bpy.ops.render.render(write_still=True)
