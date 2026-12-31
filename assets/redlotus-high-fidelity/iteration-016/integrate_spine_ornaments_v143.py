import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v142.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
old=s.objects['Independent spine assembly | vertebra_ridges'];assert not old.hide_render
# Keep existing old dark plates, central backing and all upper blue and red ornaments.
supports=[s.objects[n] for n in ('Independent spine assembly | vertebra_plates','Independent spine assembly | back_base','Independent spine assembly | back_rim','Rear central tapered backplate')]
ts=[tree(o) for o in supports]
def ray(x,z):
 H=[]
 for T in ts:
  p,n,k,d=T.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))
  if p is not None:H.append((p,n))
 return max(H,key=lambda a:a[0].y) if H else (None,None)
# Import genuine Bob six independently modeled mesh parts once, then duplicate their editable data per plaque.
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/spine-ornament-v143.glb'));new=[o for o in s.objects if o not in before];templates=[]
for o in new:
 if o.type=='MESH':templates.append((o.name,o.data,o.matrix_world.copy(),o))
assert len(templates)==6,len(templates)
rows=[]
for j,z in enumerate(np.linspace(-.223,-.410,13)):
 t=j/12;P,n=ray(0,float(z));assert P is not None,(j,z)
 # Actual curved rear surface tangent from immediately adjacent hit, not flat screen overlay.
 p0,_=ray(0,float(z)-.004);p1,_=ray(0,float(z)+.004)
 slope=(p1.y-p0.y)/.008 if p0 is not None and p1 is not None else 0
 axis=Vector((0,1,max(-.35,min(.35,-slope)))).normalized();u=Vector((-1,0,0));v=axis.cross(u).normalized()
 # Retain slight authored size variation: dark dark narrow lower layers and shallow curved posture.
 w=1.04-.13*t+.034*math.sin(math.pi*t*2);depth=.91+.04*math.sin(j*1.3);scale=Matrix.Diagonal((w,.84,depth,1))
 A=Matrix.Translation(P+axis*.0022)@Matrix((u,v,axis)).transposed().to_4x4()@scale
 parts=[]
 for name,me,M,o in templates:
  ob=bpy.data.objects.new('V143 independent rear spine decorative plaque %02d | '%j+name,me.copy());col.objects.link(ob);ob.matrix_world=A@M;parts.append(ob.name)
 rows.append({'actual_anchor':list(P),'part_count':len(parts),'world_depth_slope':slope,'scale_x':w})
for o in new:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
hide(old);bpy.data.orphans_purge(do_recursive=True)
assert len(rows)==13 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v143-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v143.blend'),compress=True)
(R/'spine-ornament-study-v143.json').write_text(json.dumps({'actual_new_independent_Bob_meshes':sum(r['part_count'] for r in rows),'actual_rows':rows,'archived_uniform_ridges':old.name,'real_support_meshes':[o.name for o in supports],'purely_visual_cosmetic_asset':True,'draft_not_accepted':True},indent=2))
