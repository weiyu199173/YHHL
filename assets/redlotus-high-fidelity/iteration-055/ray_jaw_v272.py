"""Actual same-camera lower face silhouette/skin ray probes (front/profile)."""
import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
body=bpy.data.objects['Continuous organic body and flexible suit']
regions={'front':{'left_jaw':(168,580,335,777),'right_jaw':(441,580,610,777),'chin_neck':(235,706,537,822),'lip_control':(321,672,460,727),'eye_control':(222,445,560,494)},'side':{'underside':(390,472,570,548),'chin':(500,470,570,527),'lip_control':(532,435,566,475),'eye_control':(516,334,560,375)}}
cdata={'front':((0.,-1.20,.156),(0,-.012,.162),125),'side':((-1.32,-.12,.102),(0,-.015,.082),85)}
out={}
for view,(loc,targ,lens)in cdata.items():
 d=bpy.data.cameras.new('jaw diagnostic camera '+view);c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=loc;c.rotation_euler=(Vector(targ)-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=lens;s.camera=c;s.render.resolution_x=780;s.render.resolution_y=960;s.render.resolution_percentage=100
 dg=bpy.context.evaluated_depsgraph_get();mesh=body.evaluated_get(dg).data
 frame=d.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);zz=frame[0].z
 hits=[]
 for tag,(x1,y1,x2,y2)in regions[view].items():
  for yy in range(y1,y2,3):
   for xx in range(x1,x2,3):
    q=Vector((xmin+(xx+.5)/780*(xmax-xmin),ymin+(1-(yy+.5)/960)*(ymax-ymin),zz))
    direction=(c.matrix_world.to_quaternion()@q).normalized();hit,loc,norm,idx,obj,mat=s.ray_cast(dg,c.location,direction,distance=5.)
    if hit:
     material=mesh.polygons[idx].material_index if obj==body and 0<=idx<len(mesh.polygons)else -1
     hits.append({'region':tag,'pixel':[xx,yy],'object':obj.name,'material_index':material,'world_hit':list(loc)})
 out[view]={'regions':regions[view],'hits':hits}
(R/f'jaw-rays-v{ver}.json').write_text(json.dumps(out,indent=2));print({k:len(v['hits'])for k,v in out.items()})
