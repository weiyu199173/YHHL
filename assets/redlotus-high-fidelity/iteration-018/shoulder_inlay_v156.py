import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v155.blend'));s=bpy.context.scene
# Independently fitted fine visual silver inlay on actual existing curved red shoulder shell, inspired
# by the original red panel's inner pale contour. No functional hardware or geometry outside costume.
m=bpy.data.materials.new('V156 satin silver fine shoulder inlaid accent');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.68,.73,.75,1);b.inputs['Metallic'].default_value=.70;b.inputs['Roughness'].default_value=.29
dg=bpy.context.evaluated_depsgraph_get();stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 o=next(o for o in s.objects if o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'));col=o.users_collection[0];ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
 out={}
 for ys,label in [(-1,'anterior'),(1,'posterior')]:
  direction=Vector((0,-ys,0));path=[];widths=[]
  # Sample actual visible red shell bounds in each transverse slice; fit inner line to
  # the true convex red surface rather than projecting arbitrary stylized paths.
  for i in range(68):
   t=i/67;x=sg*(.156+.074*t);hits=[]
   for k in range(340):
    z=-.092+.110*k/339;p,n,idx,d=T.ray_cast(Vector((x,ys*.3,z)),direction)
    if p is not None:hits.append((z,p,n))
   if len(hits)<8:continue
   low=hits[0][0];high=hits[-1][0];fraction=.42+.13*math.sin(math.pi*t)-.10*t**4
   z=low+(high-low)*fraction;p,n,idx,d=T.ray_cast(Vector((x,ys*.3,z)),direction)
   if p is None:continue
   # Offset in actual outward oriented normal direction, less than a millimetre.
   n=n.normalized()
   if n.dot(-direction)<0:n=-n
   path.append(p+n*.0010);widths.append((high-low)*1000)
  assert len(path)>55,(tag,label,len(path))
  # Avoid hard corner or detached shape. Ensure consecutive actual support samples stay bounded.
  jumps=[(a-b).length for a,b in zip(path,path[1:])]
  assert max(jumps)<.012,(tag,label,max(jumps))
  cu=bpy.data.curves.new(f'{tag} V156 true shoulder inner silver inlay {label}','CURVE');cu.dimensions='3D';cu.bevel_depth=.00072;cu.bevel_resolution=3;cu.materials.append(m);sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
  for i,(v,p) in enumerate(zip(sp.points,path)):
   t=i/(len(path)-1);v.co=(*p,1);v.radius=.35+.65*min(1,t*8,(1-t)*8)
  ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
  out[label]={'actual_support_points':len(path),'max_successive_spacing_mm':max(jumps)*1000,'actual_surface_slice_width_mm':[min(widths),max(widths)],'actual_normal_offset_mm':1}
 stats[tag]=out
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v156-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v156.blend'),compress=True);(R/'shoulder-inlay-study-v156.json').write_text(json.dumps({'actual_new_independent_inlaid_curves':4,'sides':stats,'existing_shell_and_wide_edge_trim_preserved':True,'draft_not_accepted':True},indent=2))
