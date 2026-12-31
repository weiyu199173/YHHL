import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v132.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Source rear gathered hair is wavy separated burgundy tresses rather than a broad flat slab.
# Shared smooth 3D deformation of all rear hair volumes and matching actual curves, leaving the root
# and the previously revealed blue ornament area stable.
core=s.objects['Rear cyan center luminous face'];C=sum((core.matrix_world@Vector(v) for v in core.bound_box),Vector())/8
def field(p):
 x,y,z=p
 if y<.04 or z>.274 or z<-.25:return Vector()
 root=smooth((.274-z)/.060);out=smooth((y-.04)/.035);lower=smooth((z+.25)/.055)
 clear=1-.90*G(z,C.z,.045)*G(x,C.x,.036)
 w=root*out*lower*clear
 dx=.0075*math.sin(28*z+42*x+.48)*w+.0045*math.sin(49*z-16*x+.9)*w
 dy=.0062*math.sin(30*z+48*x+.7)*G(z,.015,.165)*w
 dz=.0045*math.sin(30*x+12*z)*G(z,-.13,.075)*w
 return Vector((dx,dy,dz))
names=('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V39 independent rear wave fibers family','V19 extra individual hair strands','natural shorter nape wave','V113 physical rear','V113 natural separate rear')
stats={};n=0;mx=0;materials=set()
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in names):continue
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
 for m in o.data.materials:
  if m:materials.add(m)
adjusted=[]
for m in sorted(materials,key=lambda m:m.name):
 if not m.use_nodes or not any(k in m.name.lower() for k in ('hair','fiber','strand','auburn','burgundy','tress','filament','lock')):continue
 b=m.node_tree.nodes.get('Principled BSDF')
 if not b or b.inputs['Base Color'].is_linked:continue
 c=tuple(b.inputs['Base Color'].default_value)
 if max(c[:3])>.16 or c[0]<c[1]*1.5:continue
 # Preserve variation and dark brown body; give the naturally lighter existing hair families a slightly
 # richer reddish-violet response as in the source, not flat red paint.
 f=1.20 if c[0]>.032 else 1.08
 b.inputs['Base Color'].default_value=(min(.15,c[0]*f),c[1]*1.02,c[2]*1.12,1)
 adjusted.append(m.name)
assert n>50000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v133-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v133.blend'),compress=True)
(R/'rear-hair-wave-study-v133.json').write_text(json.dumps({'actual_reposed_geometry_points':n,'max_mm':mx*1000,'actual_object_counts':stats,'actual_updated_existing_hair_materials':adjusted,'blue_ornament_unchanged':True,'draft_not_accepted':True},indent=2))
