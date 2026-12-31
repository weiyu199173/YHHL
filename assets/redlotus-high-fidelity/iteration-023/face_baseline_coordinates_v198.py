import bpy,json,struct
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v198.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
out={}
for o in [body]+[o for o in fc.all_objects if o.type=='MESH' and not o.hide_render and 'cheek inlay' in o.name]:
 M=o.matrix_world;vs=[]
 for v in o.data.vertices:
  p=M@v.co
  if .045<p.z<.174 and p.y<.060:vs.append([v.index,*p])
 out[o.name]={'total_vertices':len(o.data.vertices),'actual_face_coordinates_world_m':vs}
(R/'face-baseline-coordinates-v198.json').write_text(json.dumps(out,separators=(',',':')))
print({k:len(v['actual_face_coordinates_world_m']) for k,v in out.items()})
