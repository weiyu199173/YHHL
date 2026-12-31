import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v147.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Actual support is the original headband and small mounting plates, not a reference projection.
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('headband','headgear','crown independent silver mounting plate','crown layered dark trim')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+k for k in p.vertices) for p in me.polygons);ev.to_mesh_clear()
assert F;T=BVHTree.FromPolygons(V,F);stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 old=[o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V74R new upper layered crown plate | ')]
 assert len(old)==9
 p,n,k,d=T.find_nearest(Vector((sg*.046,-.005,.287)));assert p is not None and d<.034
 radial=Vector((sg*.46,0,.89)).normalized();u=Vector((radial.z,0,-radial.x));B=Matrix((u,Vector((0,1,0)),radial)).transposed().to_4x4()
 A=Matrix.Translation(p+radial*.0066+Vector((0,-.003,0)))@B@Matrix.Rotation(math.radians(18),4,'X')@Matrix.Rotation(sg*.13,4,'Z')@Matrix.Diagonal((1.02,.87,.98,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/crown-wing-v148.glb'));new=[o for o in s.objects if o not in before];parts=[]
 for o in new:
  if o.type!='MESH':continue
  name=o.name;M=o.matrix_world.copy();o.parent=None;o.matrix_world=A@M;o.name=tag+' V148 independent thin Bob crown cosmetic wing | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);parts.append(o)
 for o in new:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert len(parts)==7
 for o in old:hide(o)
 stats[tag]={'new_independent_Bob_meshes':len(parts),'archived_previous_boxy_upper_group':len(old),'actual_headband_nearest_mm':d*1000,'actual_mount_point':list(p),'actual_radial_offset_mm':6.6}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v148-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v148.blend'),compress=True)
(R/'crown-wing-study-v148.json').write_text(json.dumps({'sides':stats,'purely_visual_cosmetic_wings':True,'draft_not_accepted':True},indent=2))
