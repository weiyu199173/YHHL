import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v180.blend'));s=bpy.context.scene;gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];col=next(c for c in bpy.data.collections['RED LOTUS • editable character'].children if 'chest' in c.name.lower() or 'torso' in c.name.lower());dg=bpy.context.evaluated_depsgraph_get();ev=gar.evaluated_get(dg);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear()
# Source front has a small dark abstract decorative mark on the right red chest, not rendered
# text or an imposed source texture. Independent thin actual curved cloth applique shapes.
mat=bpy.data.materials.new('V181 charcoal small original geometric garment mark');mat.use_nodes=True;b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.018,.024,.027,1);b.inputs['Metallic'].default_value=.10;b.inputs['Roughness'].default_value=.49
# compact paired bars with little descending strokes, placed inside actual upper harness
bounds=[(.054,.075,-.154,-.157),(.054,.073,-.161,-.164),(.054,.070,-.168,-.171),(.057,.060,-.169,-.180),(.066,.069,-.171,-.181)]
res=[]
for k,(x0,x1,z1,z0) in enumerate(bounds):
 nx=19;nz=5;V=[];F=[]
 for i in range(nz):
  z=z0+(z1-z0)*i/(nz-1)
  for j in range(nx):
   x=x0+(x1-x0)*j/(nx-1);p,n,idx,d=T.ray_cast(Vector((x,-.80,z)),Vector((0,1,0)));assert p is not None
   n=n.normalized()
   if n.y>0:n=-n
   V.append(p+n*.0007)
 for i in range(nz-1):
  for j in range(nx-1):
   a=i*nx+j;F.append((a,a+1,a+1+nx,a+nx))
 name=f'V181 separate fitted chest graphic stripe {k}';me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mat)
 for f in me.polygons:f.use_smooth=True
 sol=o.modifiers.new('thin decorative garment applique','SOLIDIFY');sol.thickness=.00025;sol.offset=0
 res.append({'actual_supported_vertices':len(V),'real_surface_offset_mm':.7,'name':name})
assert len(bpy.data.images)==5
s.render.filepath='//v181-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v181.blend'),compress=True);(R/'chest-mark-study-v181.json').write_text(json.dumps({'actual_independent_surface_applique_parts':res,'source_reference_manual_comparison_not_text_or_texture_projection':True,'original_body_geometry_unchanged':True,'draft_not_accepted':True},indent=2))
