import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v268.blend'))
dg=bpy.context.evaluated_depsgraph_get()
names=['Continuous organic body and flexible suit','V17 true fitted continuous hair base cap']+[f'V52 contoured crest ridge {i:02d}'for i in range(7)]+[f'V67 actual outer crest glossy flowing ridge {i}'for i in range(1,7)]
def arr(o):
 ev=o.evaluated_get(dg);m=ev.to_mesh();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);ev.to_mesh_clear();M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
r={}
for n in names:
 o=bpy.data.objects.get(n)
 if o is None:continue
 p=arr(o);bins={}
 for y in np.arange(-.13,.041,.01):
  q=p[(np.abs(p[:,1]-y)<.005)&(p[:,2]>.20)]
  if len(q):bins[str(round(y*1000))]=[len(q),round(q[:,2].max()*1000,2),round(q[:,2].min()*1000,2),round(q[:,0].min()*1000,2),round(q[:,0].max()*1000,2)]
 r[n]={'actual_evaluated_yslices_count_zmax_zmin_xmin_xmax_mm':bins,'native_count':len(o.data.vertices),'modifier_names':[m.name for m in o.modifiers]}
print(json.dumps(r,indent=2));(R/'crown-support-slices-v268.json').write_text(json.dumps(r,indent=2))
