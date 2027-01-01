import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v269.blend'))
r={}
for i in range(6):
 o=bpy.data.objects[f'V67 actual outer crest glossy flowing ridge {i}'];P=np.array([o.matrix_world@v.co for v in o.data.vertices]).reshape(76,9,3)*1000
 width=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1);long=np.linalg.norm(np.diff(P,axis=0),axis=2)
 for j in np.flatnonzero(width>15):
  print(i,j,'row widths',np.round(width[max(0,j-2):j+3],1),'row points',np.round(P[j],1).tolist(),'long',np.round(long[max(0,j-1)],1).tolist())
 r[str(i)]=P.tolist()
(R/'v67-actual-native-rows-v269.json').write_text(json.dumps(r,indent=1))
