import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v192.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
D=bpy.context.evaluated_depsgraph_get();P=[];F=[];stats=[]
for o in col.all_objects:
 if o.hide_render or o.type!='MESH':continue
 bb=[o.matrix_world@Vector(p) for p in o.bound_box]
 if max(p.z for p in bb)<.225 or max(p.y for p in bb)<-.025:continue
 ev=o.evaluated_get(D);m=ev.to_mesh();i=len(P);P.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 stats.append({'name':o.name,'bbox':[(round(min(v[i] for v in bb),4),round(max(v[i] for v in bb),4)) for i in range(3)]})
T=BVHTree.FromPolygons(P,F)
out=[]
for y in [i*.005 for i in range(-6,27)]:
 row=[]
 for x in [-.035,-.025,-.015,-.005,0,.005,.015,.025,.035]:
  p,n,i,d=T.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)))
  row.append(round(p.z,4) if p is not None else None)
 out.append({'y':round(y,4),'top_z':row})
print('Actual points',len(P),'meshes',len(stats))
print(*out,sep='\n')
(R/'rear-bridge-inventory-v192.json').write_text(json.dumps({'top_grid_x':[-.035,-.025,-.015,-.005,0,.005,.015,.025,.035],'actual_mesh_support_points':len(P),'actual_meshes':stats,'top_grid':out},indent=2))
