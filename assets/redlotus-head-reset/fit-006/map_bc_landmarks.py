"""Raycast actual independent source surfaces with inferred 2D correspondences.
The raw inferred arrays and ray correspondences are private intermediates."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();D=R/'fit-006';bpy.ops.wm.open_mainfile(filepath=str(D/'neutral-source-001/neutral-head-bases-independent-scenes.blend'))
for s in bpy.data.scenes:
 if not s.name.startswith(('B_animation','C_sculpt')):continue
 bpy.context.window.scene=s;bpy.context.view_layer.update();key=s.name[0]
 h=next(o for o in s.objects if 'neutral head subset'in o.name)
 g=np.load(D/f'{key}-source-geometry.npz');v=g['q'];t=g['tq'];b=BVHTree.FromPolygons([Vector(x)for x in v],t.tolist(),all_triangles=True)
 pred=np.load(D/f'{key}-baseline-front-landmarks-private.npz');p=pred['points'];W,H=pred['size'];wx=(p[:,0]-W/2)*.25/H;wz=-(p[:,1]-H/2)*.25/H-.017
 hits=[];ok=[]
 for x,z in zip(wx,wz):
  loc,n,face,dist=b.ray_cast(Vector((x,-.5,z)),Vector((0,1,0)),.9)
  if loc is None:hits.append([0,0,0]);ok.append(False)
  else:hits.append(loc[:]);ok.append(True)
 np.savez_compressed(D/f'{key}-ray-landmarks-private.npz',hits=np.array(hits),ok=np.array(ok),source_px=p)
 print(key,'actual source hits',sum(ok),len(ok))
