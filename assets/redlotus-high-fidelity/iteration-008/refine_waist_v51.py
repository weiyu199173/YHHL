import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v49.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)'];char=bpy.data.collections['RED LOTUS • editable character']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def center(o):return sum((o.matrix_world@Vector(p) for p in o.bound_box),Vector())/8
def change_mats(o,scale):
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  b=m.node_tree.nodes.get('Principled BSDF')
  if not b or b.inputs['Base Color'].is_linked:continue
  base=b.inputs['Base Color'].default_value
  if max(base[:3])<.08:continue
  m=m.copy();m.name='V51 selective subdued '+m.name;o.data.materials[i]=m;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*(v*scale for v in base[:3]),1)
hidden=[]
for o in list(s.objects):
 if o.hide_render:continue
 if o.name.startswith(('Silver waist clasp','Angled lower waist silver fixture')):
  hidden.append(o.name);hide(o)
bt=tree(s.objects['Complete fitted waist belt']);p,n,k,d=bt.ray_cast(Vector((.012,-1,-.468)),Vector((0,1,0)));assert p is not None
p+=Vector((0,-.003,0));A=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(Vector((.10,-1,.03)).normalized()).to_matrix().to_4x4()@Matrix.Rotation(-.27,4,'Z')@Matrix.Diagonal((1.18,1.08,1.0,1))
col=bpy.data.collections.new('V51 sculpted asymmetric waist decorative assembly');char.children.link(col)
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/waist-clasp-v50.glb'));objs=[o for o in s.objects if o not in before];cnt=0
for o in objs:
 if o.type!='MESH':continue
 mw=o.matrix_world.copy();o.parent=None;o.matrix_world=A@mw;o.name='V51 diagonal decorative waist fixture | '+o.name
 for c in tuple(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);cnt+=1
for o in objs:
 if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert cnt==8
left=[o for o in s.objects if not o.hide_render and o.type=='MESH' and o.name.startswith('L V29 curved independent decorative waist pouch |')]
if left:
 C=sum((center(o) for o in left),Vector())/len(left);M=Matrix.Translation(C)@Matrix.Diagonal((1.06,1.08,1.16,1))@Matrix.Translation(-C)
 for o in left:o.matrix_world=M@o.matrix_world;change_mats(o,.56)
clasp=[]
for o in s.objects:
 if o.hide_render or o.type!='MESH' or 'silver chest clasp' not in o.name.lower():continue
 if center(o).z<-.170:o.scale*=.83;change_mats(o,.64);clasp.append(o.name)
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v51-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v51.blend'),compress=True)
(R/'waist-study-v51.json').write_text(json.dumps({'new_independent_clasp_meshes':cnt,'old_hidden':hidden,'asymmetric_left_pouch_meshes':len(left),'lower_chest_trim_changed':clasp,'mount_ray_hit_world':list(p),'draft_not_accepted':True},indent=2))
