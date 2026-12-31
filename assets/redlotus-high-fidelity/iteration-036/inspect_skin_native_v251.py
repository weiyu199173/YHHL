import bpy,json,statistics
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v250.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());em=e.to_mesh()
print('modifiers',[(x.name,x.type,x.show_viewport,x.show_render)for x in o.modifiers]);print('base',len(m.vertices),'evaluated',len(em.vertices),'keys',len(ks));print('active',[(k.name,k.value)for k in ks if k.value])
ids=sorted({i for p in m.polygons if p.material_index==1 for i in p.vertices})
a={};coords={}
for i in ids:
 co=ks[0].data[i].co.copy()
 for k in ks[1:]:
  if k.value:co+=(k.data[i].co-k.relative_key.data[i].co)*k.value
 coords[i]=o.matrix_world@co
for name,p in {'forehead':(.01,-.105,.205),'nose':(0,-.12,.125),'cheek':(.045,-.10,.12),'temple':(.060,-.08,.18),'chin':(0,-.10,.064),'lip':(0,-.11,.085),'under_eye':(.035,-.105,.15),'nasal_wing':(.012,-.115,.124),'ear':(.08,-.025,.15)}.items():
 p=Vector(p);i=min(ids,key=lambda j:(coords[j]-p).length)
 a[name]={'index':i,'actual_native_shape_pt':list(coords[i]),'distance':(coords[i]-p).length,'attrs':{q.name:list(q.data[i].color) for q in m.color_attributes}}
print(json.dumps(a,indent=2));Path('skin-native-probes-v251.json').write_text(json.dumps(a,indent=2));e.to_mesh_clear()
