import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v126.blend'));s=bpy.context.scene
g=s.objects['V38 dense anatomical sculpted flexible suit shell'];torso=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
T=tree(g)
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=.04;return m
stitch=mat('V127 deep crimson integrated garment thread',(.052,.006,.012),.60);seam=mat('V127 dark red soft panel piping',(.082,.006,.014),.55)
stats={}
for ob in torso.objects:
 if ob.hide_render or ob.type!='CURVE' or not any(k in ob.name for k in ('fine upper chest original decorative stitch','V40 subtle red tailored upper jacket seam','V62 subtle shaped jacket panel seam')):continue
 isst='original decorative stitch' in ob.name
 inv=ob.matrix_world.inverted();old=ob.data.bevel_depth;n=0;maxd=0;valid=0
 for sp in ob.data.splines:
  if sp.type!='POLY':continue
  P=np.array([tuple(ob.matrix_world@Vector(v.co[:3])) for v in sp.points]);num=len(P)
  if num<2:continue
  # Smooth short zig-zag into contiguous tailored thread route before reprojecting to the actual garment.
  for _ in range(5 if isst else 2):
   Y=P.copy();P[1:-1,::2]=.22*Y[:-2,::2]+.56*Y[1:-1,::2]+.22*Y[2:,::2]
  for v,p in zip(sp.points,P):
   q,normal,k,d=T.ray_cast(Vector((float(p[0]),-1,float(p[2]))),Vector((0,1,0)))
   if q is None:continue
   q.y-=.00048 if isst else .00072
   orig=ob.matrix_world@Vector(v.co[:3]);maxd=max(maxd,(orig-q).length);v.co=(*(inv@q),1);valid+=1
  n+=num
 if n:
  ob.data.bevel_depth=min(old,.00043 if isst else .00066)
  ob.data.materials.clear();ob.data.materials.append(stitch if isst else seam)
  stats[ob.name]={'actual_supported_curve_points':valid,'total_curve_points':n,'maximum_adjustment_mm':maxd*1000,'bevel_depth_before':old,'bevel_depth_after':ob.data.bevel_depth}
assert len(stats)>=8 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v127-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v127.blend'),compress=True)
(R/'chest-thread-study-v127.json').write_text(json.dumps({'actual_refitted_curves':stats,'draft_not_accepted':True},indent=2))
