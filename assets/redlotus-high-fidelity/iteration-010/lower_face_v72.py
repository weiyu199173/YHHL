import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v71.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament'];head=bpy.data.collections['03 Round headphones and crown decorative cables'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def smooth(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def field(p):
 x,y,z=p;X=abs(x)
 if y>-.018 or z<.028 or z>.177 or X>.097:return Vector()
 front=smooth((-.018-y)/.055)
 protect=1-.93*g(z,.166,.011)*g(X,.033,.019)
 # Reference has more defined nose bridge and lower nasal tip and a slightly fuller cheek plane.
 bridge=g(z,.145,.019)*g(X,0,.0095)
 tip=g(z,.120,.0105)*g(X,0,.012)
 ala=g(z,.121,.0085)*g(X,.011,.006)
 cheek=g(z,.135,.018)*g(X,.044,.016)
 jaw=g(z,.083,.024)*g(X,.047,.018)
 chin=g(z,.047,.012)*g(X,0,.024)
 lip=g(z,.0855,.0062)*g(X,0,.017)
 corner=g(z,.092,.007)*g(X,.025,.006)
 dx=math.copysign(.0009*ala+.0024*cheek-.0017*jaw,x)*protect
 dy=(-.0016*bridge-.00225*tip-.0009*ala-.0012*cheek-.0011*lip+.0003*jaw)*protect
 dz=(-.0011*tip-.0013*corner-.0020*chin)
 # Gently close the center lip edge rather than widening an artificial black cavity.
 gapcenter=.0914
 dz-=.00022*math.tanh((z-gapcenter)/.0008)*g(z,gapcenter,.003)*g(X,0,.018)
 return Vector((dx,dy,dz))*front
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();tr=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return tr
def sample(tr):
 D={}
 for z in (.145,.133,.122,.111,.096,.086,.055,.047):
  p,n,k,d=tr.ray_cast(Vector((0,-1,z)),Vector((0,1,0)));D[str(z)]=None if p is None else list(p)
 return D
before=sample(tree(body))
def mesh(o):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=field(p)
  if d.length>.00004:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
 o.data.update();return n,mx*1000
main=mesh(body);attached={};done=set()
for col in (face,head,hair):
 for o in col.objects:
  if o.hide_render or o in done or o.name=='Separate organic eyes' or o.type not in ('MESH','CURVE'):continue
  if not any(k in o.name.lower() for k in ('cheek','lash','eyelid','brow','v69','forelock','asymmetric wave','swept forehead')):continue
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
     if d.length>.00004:v.co=(*(inv@(p+d)),1);n+=1
   if n:attached[o.name]=n
bpy.context.view_layer.update();after=sample(tree(body))
assert main[0]>200
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v72-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v72.blend'),compress=True)
(R/'lower-face-study-v72.json').write_text(json.dumps({'actual_face_vertices':main[0],'max_displacement_mm':main[1],'attached_objects_and_curve_points':attached,'actual_central_profile_before':before,'actual_central_profile_after':after,'original_eyes_unchanged':True,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=900;s.render.resolution_y=1080;s.cycles.samples=30;s.render.filepath=str(R/'v72-portrait.png');bpy.ops.render.render(write_still=True)
