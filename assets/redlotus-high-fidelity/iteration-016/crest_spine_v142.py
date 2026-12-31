import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v141.blend'));s=bpy.context.scene;hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# V141 side silhouette showed the swept front crest overhanging above source. Subtle actual coherent
# correction of existing volume and filaments; do not flatten wave ridges or alter rear gathered hair.
def field(p):
 x,y,z=p
 if y>-.035 or z<.235 or z>.335 or abs(x)>.084:return Vector()
 w=smooth((-.035-y)/.032)*smooth((z-.235)/.03)*smooth((.084-abs(x))/.025)
 dz=-.0054*G(z,.286,.044)*G(x,.007,.055)*w
 dy=.0027*G(z,.278,.037)*G(x,-.012,.047)*w
 return Vector((0,dy,dz))
names=('hair base cap','scalp-bound','forehead lock','forelock','crest','v117','swept asymmetric wave','flowing finer asymmetric')
pts=0;mx=0;stats={}
for o in hair.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 name=o.name.lower()
 if not any(k in name for k in names) or any(k in name for k in ('ponytail','rear','brow','lash')):continue
 inv=o.matrix_world.inverted();count=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.000035:v.co=inv@(p+d);count+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.000035:v.co=(*(inv@(p+d)),1);count+=1;mx=max(mx,d.length)
 if count:stats[o.name]=count;pts+=count
# Actual source lower spine has deep charcoal segmented trim with narrow silver highlights rather than broad
# bright silver ladder. Copy only the native material on existing rear vertebra ridges, no new functional device.
spine=[]
for o in s.objects:
 if o.hide_render or o.type!='MESH' or not ('Independent spine assembly | vertebra_ridges' in o.name or 'rib narrow dark steel trim' in o.name):continue
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  b=m.node_tree.nodes.get('Principled BSDF')
  if not b or b.inputs['Base Color'].is_linked:continue
  nm=m.copy();nm.name='V142 subdued graphite rear decorative rib '+m.name;o.data.materials[i]=nm;b=nm.node_tree.nodes['Principled BSDF'];c=tuple(b.inputs['Base Color'].default_value)
  if 'vertebra_ridges' in o.name:
   b.inputs['Base Color'].default_value=(.065,.083,.095,1);b.inputs['Metallic'].default_value=.42;b.inputs['Roughness'].default_value=.48
  else:
   b.inputs['Base Color'].default_value=(*(c[j]*.82 for j in range(3)),1);b.inputs['Roughness'].default_value=max(.46,b.inputs['Roughness'].default_value)
  spine.append(o.name)
assert pts>5000 and spine and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v142-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v142.blend'),compress=True)
(R/'crest-spine-study-v142.json').write_text(json.dumps({'actual_existing_hair_points':pts,'hair_max_mm':mx*1000,'per_object_points':stats,'actual_existing_rear_rib_materials':spine,'draft_not_accepted':True},indent=2))
