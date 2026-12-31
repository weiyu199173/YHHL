import bpy,json,math,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();o=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();M=o.matrix_world;P=[M@v.co for v in me.vertices];F=[tuple(f.vertices)for f in me.polygons];b=BVHTree.FromPolygons(P,F);ev.to_mesh_clear()
# actual front-surface hits on a physical metric grid
res={}
for zm in range(45,196,5):
 z=zm/1000;row={}
 for xm in [0,5,10,15,20,25,30,40,50,60,70,80]:
  p,n,i,d=b.ray_cast(Vector((xm/1000,-.25,z)),Vector((0,1,0)),.28)
  if p is not None:row[str(xm)]=[round(p.y*1000,2),[round(k,3)for k in n]]
 res[str(zm)]=row
(R/f"face-surface-v{os.environ.get('RL_VERSION','240')}-grid.json").write_text(json.dumps(res,indent=2))
print('rows front surface y (mm)')
for zm,row in res.items(): print(zm,{k:v[0]for k,v in row.items()})
