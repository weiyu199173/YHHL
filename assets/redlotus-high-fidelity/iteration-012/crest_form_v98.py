import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v97r.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
# Source crest is lifted and combed in a swept crescent rather than a uniform flat wedge. Common field applied
# to the actual existing sculpted volume and attached physical fiber paths. No texture projection.
def field(p):
 x,y,z=p
 if y>-.036 or z<.185 or z>.330:return Vector()
 front=smooth((-.036-y)/.045)
 # Lift central and right crest higher, with clearer root shadow and narrower fringe near the forehead.
 high=g(z,.266,.043)*g(x,.010,.070)
 rim=g(z,.228,.031)*g(x,.038,.046)
 dz=(.0085*high+.0048*rim)*front
 dy=(-.0045*high+.0025*g(z,.222,.020)*g(x,.004,.045))*front
 dx=-.0027*g(z,.267,.035)*g(x,-.018,.054)*front
 return Vector((dx,dy,dz))
names=('V17 true fitted continuous','V17 scalp-bound separate brush flow','V17 separated swept forehead lock','V22 independently swept asymmetric wave','V22 flowing finer asymmetric','V39 distinct fine forelock','V52 contoured crest ridge','V52 continuous crest strand','V23 contoured swept root','V67 actual outer crest','V67 individual front outer crest')
stats={};n=0;mx=0;materials=set()
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(o.name.startswith(k) for k in names):continue
 inv=o.matrix_world.inverted();cnt=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.00005:v.co=inv@(p+d);cnt+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.00005:v.co=(*(inv@(p+d)),1);cnt+=1;mx=max(mx,d.length)
 if cnt:stats[o.name]=cnt;n+=cnt
 if o.name.startswith(('V67','V52','V22')):
  for m in o.data.materials:
   if m:materials.add(m)
# Add subtle warm multiplicative color on existing physical strands only, no broad artificial red sheen.
nm=0
for m in materials:
 if not m.use_nodes:continue
 b=m.node_tree.nodes.get('Principled BSDF')
 if not b or b.inputs['Base Color'].is_linked:continue
 c=b.inputs['Base Color'].default_value
 if max(c[:3])>.17:continue
 b.inputs['Base Color'].default_value=(min(.17,c[0]*1.20),min(.12,c[1]*1.12),min(.14,c[2]*1.03),1)
 b.inputs['Roughness'].default_value=max(.36,b.inputs['Roughness'].default_value);nm+=1
assert n>1000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v98-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v98.blend'),compress=True)
(R/'crest-form-study-v98.json').write_text(json.dumps({'existing_actual_hair_points_reposed':n,'per_object_points':stats,'maximum_displacement_mm':mx*1000,'refined_materials':nm,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V98 straight frontal face actual inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(0,-1.10,.170);c.rotation_euler=(Vector((0,0,.170))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.31;d.dof.use_dof=False;s.camera=c
s.render.resolution_x=840;s.render.resolution_y=840;s.cycles.samples=30;s.render.filepath=str(R/'v98-crest.png');bpy.ops.render.render(write_still=True)
