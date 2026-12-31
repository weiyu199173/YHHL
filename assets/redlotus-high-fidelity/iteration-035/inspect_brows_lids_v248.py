import bpy,json
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v247.blend'))
def pt(v):return [round(float(x),6) for x in v]
char=bpy.data.collections['RED LOTUS • editable character'];d=[]
for o in char.all_objects:
 if any(k in o.name.lower() for k in ['brow','lash','eye','lid','tear','waterline']):
  r={'name':o.name,'type':o.type,'bound': [pt(o.matrix_world @ Vector(v)) for v in o.bound_box], 'mats':[m.name for m in o.data.materials],'matrix':[pt(v) for v in o.matrix_world]}
  if o.type=='CURVE':
   r.update(splines=len(o.data.splines),bevel=o.data.bevel_depth,bevel_res=o.data.bevel_resolution,first=[pt(p.co) for p in o.data.splines[0].points] if o.data.splines[0].type!='BEZIER' else [pt(p.co) for p in o.data.splines[0].bezier_points])
  elif o.type=='MESH':r.update(verts=len(o.data.vertices),faces=len(o.data.polygons))
  d.append(r)
Path('brows-lids-inventory-v248.json').write_text(json.dumps(d,indent=2));print(len(d))
