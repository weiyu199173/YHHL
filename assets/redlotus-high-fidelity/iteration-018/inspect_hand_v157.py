import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v157.blend'));s=bpy.context.scene
out=[]
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 if not any(k in o.name.lower() for k in ('hand','glove','finger','knuckle','palm')):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 out.append({'name':o.name,'type':o.type,'lo':lo,'hi':hi,'collections':[c.name for c in o.users_collection],'verts':len(o.data.vertices) if o.type=='MESH' else None,'materials':[m.name for m in o.data.materials]})
(R/'hand-inventory-v157.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
