import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v165.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return t
mat=bpy.data.materials.new('V166 graphite cosmetic cap support');mat.use_nodes=True;b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.021,.030,.042,1);b.inputs['Metallic'].default_value=.5;b.inputs['Roughness'].default_value=.39
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 o=next(o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V148 independent thin Bob crown cosmetic wing') and o.name.endswith('top_dark'));T=tree(o)
 p,n,k,d=T.find_nearest(Vector((sg*.047,-.016,.301)));assert p is not None and d<.02
 axis=Vector((sg*.22,-.82,.53)).normalized();u=Vector((sg*.36,0,.93));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u).normalized()
 A=Matrix.Translation(p+axis*.0025+u*.004)@Matrix((u,v,axis)).transposed().to_4x4()@Matrix.Diagonal((.94,.90,1,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/crown-cap-v166.glb'));new=[ob for ob in s.objects if ob not in before];parts=[]
 for ob in new:
  if ob.type!='MESH':continue
  name=ob.name;M=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=A@M;ob.name=tag+' V166 independent upper crown cosmetic cap | '+name
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);parts.append(ob)
 for ob in new:
  if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
 assert len(parts)==6
 bpy.context.view_layer.update()
 base=next(ob for ob in parts if ob.name.endswith('base'));me=base.data;me.calc_loop_triangles();pairs=[]
 for tr in me.loop_triangles:
  a,b,c=(base.matrix_world@me.vertices[i].co for i in tr.vertices)
  for j in range(8):
   for h in range(8-j):
    x=j/7;y=h/7;q=a*x+b*y+c*(1-x-y);r,nn,ii,dist=T.find_nearest(q)
    if r is not None:pairs.append((dist,q,r))
 pairs.sort(key=lambda t:t[0]);dist,q,r=pairs[0];bridge=False
 assert dist<.012
 # If the new visual cap floats off its actual inherited decorative plaque, fit a tiny visual
 # backing pad between closest real points. This has no real hardware function.
 if dist>.0014:
  direction=(q-r).normalized();bpy.ops.mesh.primitive_cube_add(size=1,location=(q+r)/2);ob=bpy.context.object;ob.name=tag+' V166 independent actual cap-to-plaque decorative pad';ob.scale=(.005,.004,dist+.001);ob.rotation_euler=direction.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);ob.data.materials.append(mat);be=ob.modifiers.new('rounded visual edge','BEVEL');be.width=.00055;be.segments=4;bridge=True
 stats[tag]={'actual_imported_independent_meshes':len(parts),'actual_inherited_plaque_point':list(p),'nearest_support_gap_mm':dist*1000,'actual_dense_support_points':len(pairs),'new_independent_cosmetic_pad':bridge}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v166-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v166.blend'),compress=True);(R/'crown-cap-study-v166.json').write_text(json.dumps({'sides':stats,'actual_original_headband_and_earcup_preserved':True,'draft_not_accepted':True},indent=2))
