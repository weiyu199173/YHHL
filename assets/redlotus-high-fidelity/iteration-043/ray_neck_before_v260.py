import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'private-render-copy-v259.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# An actual alternative physical camera/studio lighting test of the exact V259 shape,
# not a synthetic replacement face or paintover. Master and original orthographic
# camera/light inventory stay unchanged. User explicitly wants realistic near interaction.
for o in list(char.all_objects):
 if o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.33:o.hide_render=True
def adj(prefix,pos,target,power,size,color):
 o=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix))
 o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
 return {'name':o.name,'power':power,'size':size,'color':color,'position':pos}
lights=[
 adj('V30 key broad',(-1.03,-.61,.55),(0,-.035,.145),44,.49,(1,.91,.86)),
 adj('V30 cyan-gray fill',(-.80,.55,.36),(0,-.030,.145),8,.92,(.94,.97,1.)),
 adj('V30 warm edge',(.70,.36,.62),(0,.01,.16),17,.52,(1.,.69,.63)),
 adj('V30 cool strip',(.50,-.63,.36),(0,.015,.15),12,.55,(.82,.91,1.)),
 adj('V30 low level',(0,-1.02,-.34),(0,-.02,.09),3,.73,(1.,.95,.94)),
 adj('V30 rear neutral',(.83,.98,.09),(0,.02,.12),7,.78,(.88,.94,1.))]
# Physical camera perspective close portrait. Moderate focal length and soft, subtle DOF.
d=bpy.data.cameras.new('V259 profile portrait 85mm');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.32,-.12,.102)
target=Vector((0,-.015,.082));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=85
d.dof.use_dof=True;d.dof.focus_distance=(Vector((0,-.100,.165))-c.location).length;d.dof.aperture_fstop=7.1;s.camera=c
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
# Camera-space actual ray grid, restricted region of visible coiffure.
import collections
dg=bpy.context.evaluated_depsgraph_get();s.render.resolution_x=780;s.render.resolution_y=960
frame=d.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);zz=frame[0].z
result=[];hits=collections.Counter()
for yy in range(397,578,7):
 for xx in range(238,575,7):
  q=Vector((xmin+(xx+.5)/780*(xmax-xmin),ymin+(1-(yy+.5)/960)*(ymax-ymin),zz))
  direction=(c.matrix_world.to_quaternion()@q).normalized()
  hit,loc,norm,idx,obj,mat=s.ray_cast(dg,c.location,direction,distance=5.)
  if hit:
   hits[obj.name]+=1;result.append({'pixel':[xx,yy],'object':obj.name,'world_hit':list(loc),'normal':list(norm),'poly':idx})
(R/'neck-rays-before-v260.json').write_text(json.dumps({'camera':'V259 85mm profile exact','counts':hits,'hits':result},indent=2))
print(hits.most_common(30))

for obj in s.objects:
 if obj.type=='MESH' and not obj.hide_render and any(term in obj.name.lower() for term in ('collar','neck','nape','body and flexible')):
  pts=[obj.matrix_world@Vector(v)for v in obj.bound_box];print(obj.name,len(obj.data.vertices),[m.name for m in obj.data.materials],[[min(v[i]for v in pts)for i in range(3)],[max(v[i]for v in pts)for i in range(3)]])
