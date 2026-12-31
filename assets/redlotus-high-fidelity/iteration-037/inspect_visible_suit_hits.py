"""Raycast actual rendered upper-body camera pixel locations to identify visible clothing, not hidden body material."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();origin=Vector((.34,-1.85,.095));target=Vector((0,-.015,-.16));rot=(target-origin).to_track_quat('-Z','Y')
r={}
# The sampled pixel positions are in the actual V252/V253 fixed camera render.
for name,(x,y) in {'left_chest':(310,470),'left_chest_lower':(325,550),'right_chest':(430,480),'right_chest_lower':(430,550),'left_sleeve':(145,490),'right_sleeve':(632,490),'left_waist':(286,665),'right_waist':(480,675),'left_harness':(222,498),'right_harness':(515,500),'suit_lower':(270,895)}.items():
 dx=(x/780-.5)*36*(780/960)/84;dy=(.5-y/960)*36/84;dir=rot@Vector((dx,dy,-1));hit,loc,n,idx,obj,matrix=s.ray_cast(dg,origin,dir.normalized(),distance=4.)
 if hit:
  ev=obj.evaluated_get(dg);mi=ev.data.polygons[idx].material_index if ev.type=='MESH' and 0<=idx<len(ev.data.polygons) else None
  mats=[m.name if m else None for m in ev.data.materials]if hasattr(ev.data,'materials')else[]
  r[name]={'pixel':[x,y],'actual_hit_object':obj.name,'world_hit':list(loc),'evaluation_face_index':idx,'material_index':mi,'actual_material':mats[mi] if mi is not None and mi<len(mats) else None}
 else:r[name]={'pixel':[x,y],'no_hit':True}
(R/'visible-suit-hit-study-v254.json').write_text(json.dumps(r,indent=2));print('ACTUAL VISIBLE RAY HITS',r)
