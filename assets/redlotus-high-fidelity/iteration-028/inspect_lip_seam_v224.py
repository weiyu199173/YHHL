import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v224.blend'));s=bpy.context.scene
c=bpy.data.objects.new('Inspection exact macro camera',bpy.data.cameras.new('Inspection lens'));s.collection.objects.link(c);c.location=(.018,-1.20,.154);c.rotation_euler=(Vector((0,-.035,.132))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='PERSP';c.data.sensor_fit='VERTICAL';c.data.sensor_height=36;c.data.lens=165;s.camera=c;s.render.resolution_x=800;s.render.resolution_y=960;s.render.resolution_percentage=100
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
frame=c.data.view_frame(scene=s);xmin=min(p.x for p in frame);xmax=max(p.x for p in frame);ymin=min(p.y for p in frame);ymax=max(p.y for p in frame);zz=frame[0].z
out=[]
prev=json.loads((R/'lip-seam-geometry-v222.json').read_text())['ray_samples']
for p in prev:
 x,y=p['x'],p['y'];point=Vector((xmin+(x+.5)/800*(xmax-xmin),ymax-(y+.5)/960*(ymax-ymin),zz));dr=(c.matrix_world.to_3x3()@point).normalized()
 ok,loc,normal,idx,obj,_=s.ray_cast(dg,c.location,dr)
 out.append({'x':x,'y':y,'hit':ok,'object':obj.name if ok else None,'location':list(loc) if ok else None,'polygon':idx if ok else None})
(R/'lip-seam-geometry-v224.json').write_text(json.dumps({'same_165mm_camera':True,'ray_samples':out,'v221_reference_back_surface_hits':sum(p['hit'] and p['location'][1]>-.04 for p in prev),'v224_back_surface_hits':sum(p['hit'] and p['location'][1]>-.04 for p in out)},indent=2))
print('actual rays',len(out),'back surface prior/current',sum(p['hit'] and p['location'][1]>-.04 for p in prev),sum(p['hit'] and p['location'][1]>-.04 for p in out))
