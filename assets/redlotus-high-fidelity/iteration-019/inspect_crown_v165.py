import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v165.blend'));s=bpy.context.scene
res=[]
for o in s.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('V148 independent thin Bob crown','V153 independent thin profile','V154 independent clip','Curved headband')):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];res.append({'name':o.name,'min':[min(v[k] for v in p) for k in range(3)],'max':[max(v[k] for v in p) for k in range(3)],'center':list(sum(p,Vector())/len(p)),'matrix':[list(x) for x in o.matrix_world]})
(R/'crown-inventory-v165.json').write_text(json.dumps(res,indent=2))
for x in res:print(x['name'],[round(z*1000) for z in x['min']],[round(z*1000) for z in x['max']])
