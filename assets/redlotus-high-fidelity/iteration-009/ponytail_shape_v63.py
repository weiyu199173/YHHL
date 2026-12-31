import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v62.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(p):
 # Coherent field over existing physical rear locks and individual fibers; no new projected hair asset.
 x,y,z=p
 if y<.026 or z>.279 or z<-.26:return Vector()
 t=max(0,min(1,(.279-z)/.43));f=smooth(t/.35);e=math.sin(math.pi*t)**.78
 width=.215*e
 dx=x*width+.006*e*math.sin(t*math.tau*1.2+x*32)
 dy=.008*f+.005*math.sin(t*math.tau*1.13+x*26)*e
 dz=-.025*f*t**1.7
 return Vector((dx,dy,dz))
stats={};maxd=0;material_set=set();n=0
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in ('V25 high gathered individually tapering wavy lock','V17 separately sculpted long wavy ponytail lock','V39 independent rear wave fibers family','natural shorter nape wave')):continue
 inv=o.matrix_world.inverted();cnt=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=o.matrix_world@v.co;d=field(p)
   if d.length>.00008:v.co=inv@(p+d);cnt+=1;maxd=max(maxd,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);d=field(p)
    if d.length>.00008:v.co=(*(inv@(p+d)),1);cnt+=1;maxd=max(maxd,d.length)
 if cnt:stats[o.name]=cnt;n+=cnt
 for m in o.data.materials:
  if m:material_set.add(m)
# Warm existing physical hair materials slightly and adjust fiber anisotropy; not a substitute for geometry.
warm=0
for m in material_set:
 if not m.use_nodes:continue
 b=m.node_tree.nodes.get('Principled BSDF')
 if not b or b.inputs['Base Color'].is_linked:continue
 c=b.inputs['Base Color'].default_value
 if max(c[:3])>.15:continue
 b.inputs['Base Color'].default_value=(min(.18,c[0]*1.16),min(.12,c[1]*1.07),min(.13,c[2]*.95),1);b.inputs['Anisotropic'].default_value=.72
 warm+=1
assert n>1000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v63-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v63.blend'),compress=True)
(R/'ponytail-shape-study-v63.json').write_text(json.dumps({'actual_rear_hair_points_changed':n,'affected_mesh_curve_objects':stats,'max_local_displacement_mm':maxd*1000,'warm_existing_material_count':warm,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V63 real rear hairstyle comparison');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.17,1.18,.13);cam.rotation_euler=(Vector((0,.035,.065))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.66;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=980;s.cycles.samples=40;s.render.filepath=str(R/'v63-hair.png');bpy.ops.render.render(write_still=True)
