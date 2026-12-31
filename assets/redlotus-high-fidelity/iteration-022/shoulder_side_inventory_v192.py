import bpy,json
from pathlib import Path
from mathutils import Vector
from collections import Counter
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v192.blend'));s=bpy.context.scene
pos=Vector((-1.35,-.025,.11));t=Vector((0,.052,.105));rot=(t-pos).to_track_quat('-Z','Y');D=bpy.context.evaluated_depsgraph_get()
def ray(x,y):
 root=pos+rot@Vector(((x/720-.5)*.60*720/850,(.5-y/850)*.60,0))
 h,p,n,i,o,M=s.ray_cast(D,root,rot@Vector((0,0,-1)))
 return {'xy':[x,y],'name':o.name if h else None,'p':list(p) if h else None}
r=[ray(x,y) for y in range(650,751,10) for x in range(340,476,15)]
print(Counter(a['name'] for a in r));print(*[a for a in r if a['name'] is not None],sep='\n')
(R/'shoulder-side-inventory-v192.json').write_text(json.dumps(r,indent=2))
