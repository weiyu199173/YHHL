import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v157.blend'));s=bpy.context.scene;o=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=o.data;at=me.color_attributes['CostumeColor'];print('domain',at.domain,'points',len(at.data),'verts',len(me.vertices))
T=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);out=[]
for z in [ -.36,-.39,-.42,-.45,-.48,-.51,-.54,-.57,-.60,-.63]:
 row=[]
 for x in [0,.015,.03,.045,.06,.075,.09,.105,.12,.135,.15]:
  p,n,i,d=T.ray_cast(Vector((x,-.7,z)),Vector((0,1,0)))
  if p is None:row.append(None);continue
  poly=me.polygons[i];c=tuple(sum(at.data[j].color[k] for j in poly.vertices)/len(poly.vertices) for k in range(3));row.append({'x':x,'y':p.y,'color':[round(v,3) for v in c]})
 out.append({'z':z,'hits':row})
(R/'pelvis-color-study-v157.json').write_text(json.dumps(out,indent=2))
for r in out:print(r['z'],''.join(' ' if q is None else 'R' if q['color'][0]>.06 and q['color'][0]>2.2*q['color'][1] else 'D' for q in r['hits']))
