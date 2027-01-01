"""True camera rays at fixed screen pixels, with actual evaluated mesh vertex-color
interpolation over Blender evaluated loop triangles. No invented screen labels."""
import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import closest_point_on_tri
R=Path.cwd();ver=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();mesh=body.evaluated_get(dg).data
mesh.calc_loop_triangles();by={}
for t in mesh.loop_triangles:by.setdefault(t.polygon_index,[]).append(t.vertices[:])
attrs={n:mesh.color_attributes.get(n) for n in ['MakeupMasksV11','V266 native local complexion','V274 native upper lower vermilion optical weights']}
def interpolate(idx,loc):
 pts=body.matrix_world.inverted()@loc;tri=min(by[idx],key=lambda t:(closest_point_on_tri(pts,*(mesh.vertices[i].co for i in t))-pts).length_squared)
 a,b,c=[mesh.vertices[i].co for i in tri];u=b-a;v=c-a;w=pts-a;d00=u.dot(u);d01=u.dot(v);d11=v.dot(v);d20=w.dot(u);d21=w.dot(v);den=d00*d11-d01*d01
 if abs(den)<1e-20:return {}
 b1=(d11*d20-d01*d21)/den;b2=(d00*d21-d01*d20)/den;weights=np.clip([1-b1-b2,b1,b2],0,1);weights/=weights.sum()
 return {n:[float(x)for x in sum(weights[i]*np.array(attr.data[k].color)for i,k in enumerate(tri))]for n,attr in attrs.items()if attr and attr.domain=='POINT'}
regions={'front':{'lip':(313,663,468,733,2),'nose_control':(330,545,449,650,4),'cheek_control':(220,560,310,655,4),'eye_control':(222,445,560,494,4)},'side':{'lip':(530,438,573,480,1),'nose_control':(532,365,584,434,3),'eye_control':(516,334,553,366,3)}}
cdata={'front':((0.,-1.20,.156),(0,-.012,.162),125),'side':((-1.32,-.12,.102),(0,-.015,.082),85)}
out={}
for view,(loc,targ,lens)in cdata.items():
 d=bpy.data.cameras.new('lip diagnostic camera '+view);c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=loc;c.rotation_euler=(Vector(targ)-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=lens;s.camera=c;s.render.resolution_x=780;s.render.resolution_y=960;s.render.resolution_percentage=100
 dg=bpy.context.evaluated_depsgraph_get();frame=d.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);zz=frame[0].z
 hits=[]
 for tag,(x1,y1,x2,y2,step)in regions[view].items():
  for yy in range(y1,y2,step):
   for xx in range(x1,x2,step):
    q=Vector((xmin+(xx+.5)/780*(xmax-xmin),ymin+(1-(yy+.5)/960)*(ymax-ymin),zz));direction=(c.matrix_world.to_quaternion()@q).normalized();hit,loc,norm,idx,obj,mat=s.ray_cast(dg,c.location,direction,distance=5.)
    if hit:
     material=mesh.polygons[idx].material_index if obj==body and 0<=idx<len(mesh.polygons)else -1
     row={'region':tag,'pixel':[xx,yy],'object':obj.name,'material_index':material,'world_hit':list(loc)}
     if material==1:row['weights']=interpolate(idx,loc)
     hits.append(row)
 out[view]={'regions':regions[view],'hits':hits}
(R/f'lip-rays-v{ver}.json').write_text(json.dumps(out,indent=2));print({k:len(v['hits'])for k,v in out.items()})
