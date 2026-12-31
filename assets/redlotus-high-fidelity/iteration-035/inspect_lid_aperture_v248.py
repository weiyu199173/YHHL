import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v247.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();b=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=False)
r={}
for s in (-1,1):
 a=[]
 for x in range(15,57):
  vals=[]
  for iz in range(1500,1781,2):
   z=iz/10000;h=b.ray_cast(Vector((s*x/1000,-.3,z)),Vector((0,1,0)),.5)[0];vals.append((z,h.y if h else None))
  # boundaries of aperture through body front, deep-threshold chosen from evaluated ray evidence
  bands=[];start=None
  for z,y in vals:
   deep=y is None or y>-.078
   if deep and start is None:start=z
   if not deep and start is not None:bands.append([start,z-.0002]);start=None
  if start is not None:bands.append([start,vals[-1][0]])
  a.append((x,bands))
 r[str(s)]=a
 print(s,a)
Path('lid-aperture-probes-v248.json').write_text(json.dumps(r,indent=2));e.to_mesh_clear()
