import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v175.blend'));s=bpy.context.scene
res=[]
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('harness','chest clasp','coupler','chest','belly','abdomen')):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 if min(abs(lo[0]),abs(hi[0]))>.25 or hi[2]<-.45 or lo[2]>.02:continue
 res.append({'name':o.name,'min':lo,'max':hi,'type':o.type,'materials':[m.name for m in o.data.materials],'collections':[c.name for c in o.users_collection]})
(R/'harness-inventory-v175.json').write_text(json.dumps(res,indent=2))
for o in res:print(o['name'],[round(v*1000) for v in o['min']],[round(v*1000) for v in o['max']],o['materials'])
