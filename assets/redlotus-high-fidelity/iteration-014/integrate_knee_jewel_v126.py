import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v125.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
def lens(n,c,e,rough=.24):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=.06;return m
ruby=lens('V126 actual red decorative polished lens',(.85,.012,.018),2.5)
warm=lens('V126 actual bright red decorative highlights',(1,.035,.021),4.8)
ankle=lens('V126 actual luminous red ankle face',(.86,.008,.012),3.3)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell'];p=s.objects[tag+' knee guard | face_plate'];slot=s.objects[tag+' knee guard | status_slot'];line=s.objects[tag+' knee guard | status_line'];C=center(line);T=tree(p)
 hit,n,k,d=T.ray_cast(Vector((C.x,-1,C.z)),Vector((0,1,0)));assert hit is not None
 hide(slot);hide(line)
 # Place independently authored Bob decorative layers on actual physical cap, face plane follows local normal.
 axis=Vector((0,-1,0));u=Vector((1,0,0));v=axis.cross(u).normalized();basis=Matrix((u,v,axis)).transposed().to_4x4();M=Matrix.Translation(hit+axis*.002)@basis
 old=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/knee-jewel-v126.glb'));new=[o for o in s.objects if o not in old];count=0
 for ob in new:
  if ob.type!='MESH':continue
  name=ob.name;mw=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=M@mw;ob.name=tag+' V126 individual Bob red knee cosmetic inlay | '+name
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);count+=1
  if 'ruby' in name.lower() or 'highlight' in name.lower():ob.data.materials.clear();ob.data.materials.append(warm if 'highlight' in name.lower() else ruby)
 for ob in new:
  if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
 assert count==4,(tag,count)
 changed=[]
 for n,m in [(tag+' V37 round red ankle face',ankle),(tag+' V37 single bright red decorative ankle ring',ruby),(tag+' V56R red curved independent insert',ruby),(tag+' V56R bright narrow decorative highlight',warm),(tag+' V41 heel subtle red optical detail',ankle)]:
  ob=s.objects[n];ob.data.materials.clear();ob.data.materials.append(m);changed.append(n)
 stats[tag]={'new_independent_Bob_parts':count,'existing_knee_slot_and_line_archived':True,'actual_front_placement':list(hit),'existing_ankle_visual_materials_updated':changed}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v126-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v126.blend'),compress=True)
(R/'knee-jewel-study-v126.json').write_text(json.dumps({'sides':stats,'cosmetic_only':True,'draft_not_accepted':True},indent=2))
