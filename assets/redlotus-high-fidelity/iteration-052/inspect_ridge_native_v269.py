import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'))
data={}
for o in bpy.data.objects:
 if not o.name.startswith('V52 contoured crest ridge'):continue
 m=o.data
 if len(m.vertices)%11:continue
 p=np.array([o.matrix_world@v.co for v in m.vertices])
 rings=p.reshape(-1,11,3);center=rings.mean(1)
 data[o.name]={'centers_mm':(center*1000).round(3).tolist(),'radii_mm':np.max(np.linalg.norm(rings-center[:,None,:],axis=2),axis=1).round(6).tolist(),'first_faces':[tuple(p.vertices)for p in m.polygons[:15]],'count':len(m.vertices)}
print(json.dumps(data,indent=2));(R/'ridge-native-centers-v269.json').write_text(json.dumps(data,indent=2))
