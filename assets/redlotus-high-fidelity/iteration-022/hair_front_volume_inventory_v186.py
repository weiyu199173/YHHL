import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v186.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
out=[]
for o in col.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 bb=[o.matrix_world@Vector(p) for p in o.bound_box]
 if min(p.y for p in bb)>-.075 or max(p.z for p in bb)<.20:continue
 if o.type=='MESH':pts=[o.matrix_world@v.co for v in o.data.vertices]
 else:pts=[o.matrix_world@Vector(v.co[:3]) for sp in o.data.splines if sp.type=='POLY' for v in sp.points]
 pts=[p for p in pts if p.y<-.080 and p.z>.20]
 if not pts:continue
 out.append({'name':o.name,'type':o.type,'actual_region_points':len(pts),'minimum_y':min(p.y for p in pts),'maximum_z':max(p.z for p in pts),'most_forward_point':list(min(pts,key=lambda v:v.y))})
out.sort(key=lambda a:a['minimum_y'])
(R/'hair-front-volume-inventory-v186.json').write_text(json.dumps(out,indent=2))
print(*out[:25],sep='\n')
print('collar pieces')
for o in s.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name.lower() for k in ('collar','neck','throat')):continue
 bb=[o.matrix_world@Vector(p) for p in o.bound_box]
 print(o.name,[(round(min(v[i] for v in bb),4),round(max(v[i] for v in bb),4)) for i in range(3)])
