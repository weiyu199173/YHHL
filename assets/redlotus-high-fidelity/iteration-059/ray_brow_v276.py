"""Actual fixed-camera geometric first-hit diagnostics, not alpha-composited visibility.
Counts actual brow fiber and checks unrelated control rays. Coordinates are full
1560x1920 raster pixels for the same view as the cropped 64spp eye macro."""
import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene
cdata={'front':((0.,-1.20,.156),(0,-.012,.162),125),'side':((-1.32,-.12,.102),(0,-.015,.082),85)}
regions={'front':{'L_tail':(400,800,485,900,1),'L_core':(485,800,625,900,1),'L_head':(625,800,715,900,1),'R_head':(845,800,935,900,1),'R_core':(935,800,1075,900,1),'R_tail':(1075,800,1180,900,1),'L_eye_control':(444,920,706,1021,3),'R_eye_control':(851,920,1137,1021,3),'nose_control':(690,1030,870,1240,6),'lip_control':(650,1340,914,1450,6)},'side':{'brow':(1005,625,1120,720,2),'eye_control':(1008,730,1130,792,3),'nose_control':(1050,802,1140,860,4),'lip_control':(1060,900,1138,952,4)}}
out={}
for view,(loc,targ,lens)in cdata.items():
 d=bpy.data.cameras.new('V276 camera ray '+view);c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=loc;c.rotation_euler=(Vector(targ)-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=lens;s.camera=c;s.render.resolution_x=1560;s.render.resolution_y=1920;s.render.resolution_percentage=100
 dg=bpy.context.evaluated_depsgraph_get();frame=d.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);zz=frame[0].z;rot=c.matrix_world.to_quaternion()
 hits=[]
 for tag,(x1,y1,x2,y2,step)in regions[view].items():
  for yy in range(y1,y2,step):
   for xx in range(x1,x2,step):
    q=Vector((xmin+(xx+.5)/1560*(xmax-xmin),ymin+(1-(yy+.5)/1920)*(ymax-ymin),zz));hit,loc,norm,idx,obj,mat=s.ray_cast(dg,c.location,(rot@q).normalized(),distance=5.)
    if hit:hits.append([tag,xx,yy,obj.name,*[round(t,8)for t in loc]])
 out[view]={'regions':regions[view],'hits':hits}
(R/f'brow-rays-v{ver}.json').write_text(json.dumps(out,separators=(',',':')));print({k:len(v['hits'])for k,v in out.items()})
