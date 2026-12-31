import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v183.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
for o in [body]+list(fc.objects):
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 bb=[o.matrix_world@Vector(v) for v in o.bound_box]; print(o.name, o.type,[(round(min(v[i] for v in bb),4),round(max(v[i] for v in bb),4)) for i in range(3)],'materials',[m.name for m in o.data.materials])
print('face surface rows')
for zz in [.060,.075,.090,.105,.120,.135,.150,.165,.180,.195,.210,.225,.240]:
 vs=[body.matrix_world@v.co for v in body.data.vertices if abs((body.matrix_world@v.co).z-zz)<.0015 and (body.matrix_world@v.co).y<-.02]
 print(zz,len(vs),round(max(abs(v.x) for v in vs),4) if vs else None,round(min(v.y for v in vs),4) if vs else None)
print('hair objects meshes')
for o in hair.objects:
 if o.hide_render or o.type!='MESH':continue
 if any(x in o.name for x in ['front','swept','cap','forehead','crown']):print(o.name,len(o.data.vertices))
