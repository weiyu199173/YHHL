import bpy
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v148.blend'));s=bpy.context.scene
c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 BACK'));s.camera=c;s.render.resolution_x=680;s.render.resolution_y=990;bpy.context.view_layer.update();d=c.data;fr=d.view_frame(scene=s);xs=[p.x for p in fr];ys=[p.y for p in fr];minx,maxx=min(xs),max(xs);miny,maxy=min(ys),max(ys);D=c.matrix_world.to_quaternion()@Vector((0,0,-1));dg=bpy.context.evaluated_depsgraph_get()
for py in (.355,.365,.375,.385,.395,.405,.415,.425,.435):
 for px in (.49,.50,.51):
  p=c.matrix_world@Vector((minx+(maxx-minx)*px,maxy-(maxy-miny)*py,0));ok,loc,n,idx,o,M=s.ray_cast(dg,p,D)
  if not ok:print(px,py,'none');continue
  ev=o.evaluated_get(dg);pol=ev.data.polygons[idx] if o.type=='MESH' and idx<len(ev.data.polygons) else None
  mat=ev.data.materials[pol.material_index].name if pol and pol.material_index<len(ev.data.materials) else '?'
  print(px,py,o.name,mat,tuple(round(q,4) for q in loc))
