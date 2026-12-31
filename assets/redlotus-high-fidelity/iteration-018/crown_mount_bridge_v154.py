import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v153.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
dg=bpy.context.evaluated_depsgraph_get();o=s.objects['Curved headband'];ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
mat=bpy.data.materials.new('V154 satin graphite purely decorative mounting pads');mat.use_nodes=True;b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.045,.059,.077,1);b.inputs['Metallic'].default_value=.56;b.inputs['Roughness'].default_value=.35
stats={}
for tag in ['L','R']:
 o=next(o for o in col.objects if o.name.startswith(tag+' V153 independent') and o.name.endswith('support'));me=o.data;me.calc_loop_triangles();pts=[]
 for tr in me.loop_triangles:
  a,b,c=(o.matrix_world@me.vertices[i].co for i in tr.vertices)
  for j in range(10):
   for k in range(10-j):
    x=j/9;y=k/9;p=a*x+b*y+c*(1-x-y);h,n,idx,d=T.find_nearest(p)
    if h is not None and .0015<d<.010:pts.append((d,p,h))
 pts.sort(key=lambda q:q[0]);chosen=[pts[0]];choices=[r for r in pts if (r[1]-chosen[0][1]).length>.009]
 assert choices;chosen.append(choices[0]);res=[]
 for i,(d,p,h) in enumerate(chosen):
  # Small visible artistic backing pad connects the actual decorative clip to the actual headband surface.
  # Geometry represents cosmetic character ornament only, no physical functional mechanism.
  mid=(p+h)/2;direction=(p-h).normalized();bpy.ops.mesh.primitive_cube_add(size=1,location=mid);ob=bpy.context.object;ob.name=f'{tag} V154 independent clip-to-band decorative backing pad {i}';ob.scale=(.0070,.0055,d+.0016);ob.rotation_euler=direction.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  for c in list(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);ob.data.materials.append(mat);be=ob.modifiers.new('soft tiny cosmetic bevel','BEVEL');be.width=.0008;be.segments=5;ob.modifiers.new('weighted normals','WEIGHTED_NORMAL')
  res.append({'actual_clip_band_gap_mm':d*1000,'actual_clip_point':list(p),'actual_band_point':list(h),'overlap_each_end_mm':.8})
 stats[tag]=res
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v154-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v154.blend'),compress=True);(R/'crown-mount-study-v154.json').write_text(json.dumps({'actual_new_independent_cosmetic_pads':4,'sides':stats,'prior_band_and_clip_meshes_unchanged':True,'draft_not_accepted':True},indent=2))
