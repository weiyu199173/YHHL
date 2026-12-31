import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v153.blend'));s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
 ev=o.evaluated_get(dg);m=ev.to_mesh();tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return tree
sources={n:tree(s.objects[n]) for n in ['Curved headband','V17 true fitted continuous hair base cap']}
res={}
for tag in ['L','R']:
 o=next(o for o in s.objects if o.name.startswith(tag+' V153 independent') and o.name.endswith('support'))
 coords=[o.matrix_world@v.co for v in o.data.vertices]
 # Dense actual polygon sampling, including interior triangles, not only perimeter vertices.
 me=o.data;me.calc_loop_triangles()
 for tr in me.loop_triangles:
  a,b,c=(o.matrix_world@me.vertices[i].co for i in tr.vertices)
  for j in range(7):
   for k in range(7-j):
    x=j/6;y=k/6;coords.append(a*x+b*y+c*(1-x-y))
 out={}
 for n,T in sources.items():
  ds=[T.find_nearest(p)[3] for p in coords];ds=sorted(d*1000 for d in ds if d is not None)
  out[n]={'min_mm':ds[0],'median_mm':ds[len(ds)//2],'points_within_5mm':sum(d<5 for d in ds),'samples':len(ds)}
 res[tag]=out
(R/'clip-support-check-v153.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
