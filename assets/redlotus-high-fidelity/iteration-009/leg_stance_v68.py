import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v67.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def shift(z):return .022*smooth((-.64-z)/.31)+.008*smooth((-.98-z)/.30)
def F(p,side=None):
 x,y,z=p
 if z>-.64:return p.copy()
 sg=side or (1 if x>=0 else -1);q=p.copy();q.x-=sg*shift(z)
 return q
stats={}
for o in (body,shell):
 inv=o.matrix_world.inverted();n=0;mx=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if p.z>-.64 or abs(p.x)<.009 and p.z>-.78 or abs(p.x)>.193:continue
  q=F(p);
  if p.z<-.78:
   # Preserve actual underlying inner-leg gap rather than blindly crossing the center plane.
   bound=min(shift(p.z),max(0,abs(p.x)-.006));q.x=p.x-math.copysign(bound,p.x)
  d=(p-q).length
  if d>.00004:v.co=inv@q;n+=1;mx=max(mx,d)
 o.data.update();stats[o.name]={'actual_reposed_points':n,'max_mm':mx*1000}
objects={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 N=0;flex=0
 for cn in ['10A '+label+' thigh and slanted leg band','10B '+label+' knee & shin shell','10C '+label+' boot and ankle decorative trim']:
  col=bpy.data.collections[cn]
  for o in col.objects:
   if o.hide_render or o.type not in ('MESH','CURVE'):continue
   p=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
   if p.z>-.64:continue
   # Entire shoe / ankle remains rigid, so its physical structure does not warp.
   if cn.startswith('10C ') or (o.type=='MESH' and ('knee guard |' in o.name or 'side knee' in o.name or 'calf' in o.name and len(o.data.vertices)<70)):
    d=shift(p.z);M=o.matrix_world.copy();M.translation.x-=sg*d;o.matrix_world=M;N+=1
   elif o.type=='CURVE':
    inv=o.matrix_world.inverted()
    for sp in o.data.splines:
     if sp.type!='POLY':continue
     for v in sp.points:
      q=o.matrix_world@Vector(v.co[:3]);v.co=(*(inv@F(q,sg)),1);flex+=1
   else:
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
     p=o.matrix_world@v.co;v.co=inv@F(p,sg);flex+=1
    o.data.update()
 objects[tag]={'rigid_parts':N,'surface_points':flex}
# Validate body near inner lower legs remain separated in real world coordinates (not full collision check).
for zrange in [(-1.36,-1.20),(-1.17,-1.03),(-.99,-.87)]:
 xs=[abs(v.co.x) for v in body.data.vertices if zrange[0]<v.co.z<zrange[1] and abs(v.co.x)<.18]
 assert xs and min(xs)>.002,(zrange,min(xs) if xs else None)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v68-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v68.blend'),compress=True)
(R/'leg-stance-study-v68.json').write_text(json.dumps({'body_and_shell':stats,'attached_objects':objects,'max_distal_translation_mm':30,'draft_not_accepted':True},indent=2))
s.render.resolution_x=900;s.render.resolution_y=1350;s.cycles.samples=32;s.render.filepath=str(R/'v68-front-study.png');bpy.ops.render.render(write_still=True)
