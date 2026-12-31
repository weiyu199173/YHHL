import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v150.blend'));s=bpy.context.scene
pos=Vector((-1.12,-.08,.140));target=Vector((0,-.012,.108));rot=(target-pos).to_track_quat('-Z','Y')
dg=bpy.context.evaluated_depsgraph_get()
def ray(x,y):
 # 820x1000 original image, orthographic width = height*.82
 root=pos+rot@Vector(((x/820-.5)*.47*.82,(.5-y/1000)*.47,0))
 hit,p,n,i,o,M=s.ray_cast(dg,root,rot@Vector((0,0,-1)))
 return {'xy':[x,y],'name':o.name if hit else None,'hit':list(p) if hit else None}
res=[ray(x,y) for y in range(75,256,20) for x in range(325,465,20)]
res+= [ray(x,y) for y in range(280,590,25) for x in range(480,630,25)]
(R/'profile-ray-study-v150.json').write_text(json.dumps(res,indent=2))
from collections import Counter
print(Counter(r['name'] for r in res))
