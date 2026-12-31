import bpy,json
from pathlib import Path
from mathutils import Vector
from collections import Counter
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v157.blend'));s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
# Match true inspection camera exactly. Trace pixels to actual scene objects. No source artwork pixels.
def ray(x,y):
 root=Vector(((x/850-.5)*.91*.85,-2.10,-.30+(.5-y/1000)*.91))
 hit,p,n,i,o,M=s.ray_cast(dg,root,Vector((0,1,0)))
 return {'xy':[x,y],'name':o.name if hit else None,'hit':list(p) if hit else None}
r=[ray(x,y) for x in range(205,646,22) for y in range(60,890,22)]
(R/'torso-ray-study-v157.json').write_text(json.dumps(r,indent=2))
print(Counter(x['name'] for x in r).most_common(50))
out=[]
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 if not any(k in o.name.lower() for k in ('abdomen','belt','waist','pelvis','hip','glove','hand','knuckle','palm','zipper','shoulder','chest')):continue
 if hi[2]<-.76 or lo[2]>.05:continue
 out.append({'name':o.name,'type':o.type,'lo':lo,'hi':hi,'collections':[c.name for c in o.users_collection],'verts':len(o.data.vertices) if o.type=='MESH' else None,'materials':[m.name for m in o.data.materials]})
(R/'torso-inventory-v157.json').write_text(json.dumps(out,indent=2))
for i in out:print(i['name'],[round(x*1000) for x in i['lo']],[round(x*1000) for x in i['hi']])
