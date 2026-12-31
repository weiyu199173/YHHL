import bpy,json
from pathlib import Path
from mathutils import Vector
from collections import Counter
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v171.blend'));s=bpy.context.scene
pos=Vector((-1.35,-.025,.11));target=Vector((0,.052,.105));rot=(target-pos).to_track_quat('-Z','Y');dg=bpy.context.evaluated_depsgraph_get()
def ray(x,y):
 root=pos+rot@Vector(((x/720-.5)*.60*720/850,(.5-y/850)*.60,0))
 h,p,n,i,o,M=s.ray_cast(dg,root,rot@Vector((0,0,-1)))
 return {'xy':[x,y],'name':o.name if h else None,'p':list(p) if h else None}
r=[ray(x,y) for y in range(150,251,8) for x in range(295,361,8)]
(R/'profile-spike-ray-v171.json').write_text(json.dumps(r,indent=2));print(Counter(a['name'] for a in r))
for a in r[:25]:print(a)
