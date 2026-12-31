import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v201.blend'));s=bpy.context.scene;col=bpy.data.collections['03 Round headphones and crown decorative cables']
out=[]
for o in col.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 if not any(x in o.name.lower() for x in ('headband','crown band','crown bridge','arc bridge','arched bridge','head band','overhead')):continue
 bb=[o.matrix_world@Vector(v) for v in o.bound_box]
 out.append({'name':o.name,'type':o.type,'bbox':[(round(min(p[i] for p in bb),5),round(max(p[i] for p in bb),5)) for i in range(3)],'mats':[m.name for m in o.data.materials]})
print(*out,sep='\n');(R/'crown-band-inventory-v201.json').write_text(json.dumps(out,indent=2))
