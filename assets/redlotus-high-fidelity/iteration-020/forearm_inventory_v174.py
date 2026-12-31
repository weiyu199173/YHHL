import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v174.blend'));s=bpy.context.scene
out=[]
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name.lower() for k in ('forearm','guard','brace','arm shell','wrist','cuff','glove')):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 if hi[2]<-.72 or lo[2]>-.10:continue
 out.append({'name':o.name,'min':lo,'max':hi,'type':o.type,'verts':len(o.data.vertices) if o.type=='MESH' else None,'materials':[m.name for m in o.data.materials],'collections':[c.name for c in o.users_collection]})
(R/'forearm-inventory-v174.json').write_text(json.dumps(out,indent=2))
for a in out:print(a['name'],a['verts'],[round(v*1000) for v in a['min']],[round(v*1000) for v in a['max']])
