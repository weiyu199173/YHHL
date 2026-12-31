import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v56r.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Replace V27 exposed rod-like ornaments with shaped layered decorative plates on actual headband.
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('headband','headgear','crown independent silver mounting plate','crown layered dark trim')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+k for k in p.vertices) for p in me.polygons);ev.to_mesh_clear()
assert F;bt=BVHTree.FromPolygons(V,F)
stats={}
for sign,tag in [(1,'R'),(-1,'L')]:
 hidden=[]
 for o in list(col.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('independently beveled slender crown trim','fine alternate crown crimson edge','minute crown red accent')):
   hide(o);hidden.append(o.name)
 mounted=[]
 for i,(x,z,scale) in enumerate([(.074,.265,.92),(.047,.289,.88)]):
  q=Vector((sign*x,-.005,z));p,n,idx,d=bt.find_nearest(q)
  if p is None or d>.034:raise RuntimeError('headband mount unavailable')
  radial=Vector((sign*x,0,z-.176)).normalized();tangent=Vector((radial.z,0,-radial.x));front=Vector((0,1,0));M=Matrix((tangent,front,radial)).transposed().to_4x4()
  A=Matrix.Translation(p+radial*.0015)@M@Matrix.Rotation(sign*.13,4,'Z')@Matrix.Diagonal((scale,.88,.93,1))
  before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/crown-ornament-v57.glb'));objs=[o for o in s.objects if o not in before];ct=0
  for o in objs:
   if o.type!='MESH':continue
   name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=A@mw;o.name=tag+' V58 gently arched crown decorative shell '+str(i)+' | '+name
   for c in tuple(o.users_collection):c.objects.unlink(o)
   col.objects.link(o);ct+=1
  for o in objs:
   if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
  assert ct==7;mounted.append({'independent_meshes':ct,'nearest_real_support_distance_mm':d*1000})
 stats[tag]={'previous_exposed_rods_hidden':hidden,'layered_groups':mounted}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v58-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v58.blend'),compress=True)
(R/'crown-trim-study-v58.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=40;s.render.filepath=str(R/'v58-portrait.png');bpy.ops.render.render(write_still=True)
