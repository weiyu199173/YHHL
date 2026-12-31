import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v252.blend'))
char=bpy.data.collections['RED LOTUS • editable character'];rows=[]
for o in char.all_objects:
 name=o.name.lower()
 if any(k in name for k in ['shoulder','pauldron','collar','neck','clavicle','strap','earcup','ear cup','earphone','headphone','torso']):
  if o.type not in ('MESH','CURVE'):continue
  co=[o.matrix_world@Vector(v)for v in o.bound_box];lo=[min(v[i] for v in co)for i in range(3)];hi=[max(v[i] for v in co)for i in range(3)]
  r={'name':o.name,'type':o.type,'bbox':[lo,hi],'materials':[m.name for m in o.data.materials if m],'collection':[c.name for c in o.users_collection]}
  if o.type=='MESH':r.update(vertices=len(o.data.vertices),polys=len(o.data.polygons))
  else:r.update(splines=len(o.data.splines),bevel=o.data.bevel_depth)
  rows.append(r)
R.joinpath('upper-armor-inventory-v253.json').write_text(json.dumps(rows,indent=2))
for r in rows:
 if 'shoulder' in r['name'].lower() or 'pauldron' in r['name'].lower():
  print(r['name'],r['type'],r.get('vertices',r.get('splines')),r['materials'],[[round(x,4)for x in p]for p in r['bbox']])
print('total',len(rows))
