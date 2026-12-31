import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v72.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Compare original crown's broad layered silver upper wing with existing thin plate. Replace upper group only.
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('headband','headgear','crown independent silver mounting plate','crown layered dark trim')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+k for k in p.vertices) for p in me.polygons);ev.to_mesh_clear()
assert F;bt=BVHTree.FromPolygons(V,F)
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 old=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V58 gently arched crown decorative shell 1 | ')]
 assert len(old)==7
 for o in old:hide(o)
 x,z=.046,.287;q=Vector((sg*x,-.005,z));p,n,idx,d=bt.find_nearest(q);assert p is not None and d<.034
 radial=Vector((sg*x,0,z-.176)).normalized();tangent=Vector((radial.z,0,-radial.x));M=Matrix((tangent,Vector((0,1,0)),radial)).transposed().to_4x4()
 # Slight asymmetric roll for source-like staggered plaques without changing round ear assembly.
 A=Matrix.Translation(p+radial*.0027+Vector((0,-.006,0)))@M@Matrix.Rotation(math.radians(28),4,'X')@Matrix.Rotation(sg*.18,4,'Z')@Matrix.Diagonal((.98,.95,.92,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/crown-plate-v73.glb'));objs=[o for o in s.objects if o not in before];ct=0
 for o in objs:
  if o.type!='MESH':continue
  name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=A@mw;o.name=tag+' V74R new upper layered crown plate | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);ct+=1
 for o in objs:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert ct==9,ct
 stats[tag]={'obsolete_upper_group_meshes_hidden':len(old),'new_editable_decoration_meshes':ct,'support_nearest_mm':d*1000}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v74r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v74r.blend'),compress=True)
(R/'crown-plate-study-v74r.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=900;s.render.resolution_y=1080;s.cycles.samples=30;s.render.filepath=str(R/'v74r-portrait.png');bpy.ops.render.render(write_still=True)
