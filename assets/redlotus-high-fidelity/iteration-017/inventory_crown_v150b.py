import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v150b.blend'));s=bpy.context.scene
col=bpy.data.collections['03 Round headphones and crown decorative cables']
Q=[]
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];mi=[min(v[k] for v in p) for k in range(3)];ma=[max(v[k] for v in p) for k in range(3)]
 if ma[2]>.24 and mi[2]>.20 and not any(x in o.name for x in ['cable','wire','loop','sweep']):Q.append({'name':o.name,'min':mi,'max':ma,'center':[(a+b)/2 for a,b in zip(mi,ma)]})
h=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
for o in h.objects:
 if o.hide_render or 'V78R' not in o.name:continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];Q.append({'name':o.name,'min':[min(v[k] for v in p) for k in range(3)],'max':[max(v[k] for v in p) for k in range(3)],'splines':len(o.data.splines) if o.type=='CURVE' else None})
(R/'crown-inventory-v150b.json').write_text(json.dumps(Q,indent=2))
for q in Q:print(q['name'],[round(v*1000) for v in q['min']],[round(v*1000) for v in q['max']])
