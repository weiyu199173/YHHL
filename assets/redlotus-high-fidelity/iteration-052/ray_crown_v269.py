import bpy,math,json
from pathlib import Path
from mathutils import Vector
import os
ver=os.environ['RL_VERSION'];R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/f'private-render-copy-v{ver}.blend'));s=bpy.context.scene;char=bpy.data.collections['RED LOTUS • editable character']
# An actual alternative physical camera/studio lighting test of the exact V268 shape,
# not a synthetic replacement face or paintover. Master and original orthographic
# camera/light inventory stay unchanged. User explicitly wants realistic near interaction.
for o in list(char.all_objects):
 if o is not None and o.type in ('MESH','CURVE') and max((o.matrix_world@Vector(v)).z for v in o.bound_box)<-.33:o.hide_render=True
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
d=bpy.data.cameras.new('V'+ver+' profile portrait 85mm');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(-1.32,-.12,.102)
target=Vector((0,-.015,.082));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();d.type='PERSP';d.sensor_fit='VERTICAL';d.sensor_height=36;d.lens=85
d.dof.use_dof=True;d.dof.focus_distance=(Vector((0,-.100,.165))-c.location).length;d.dof.aperture_fstop=7.1;s.camera=c
s.view_settings.exposure=-.10
try:s.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
s.render.resolution_x=780;s.render.resolution_y=960;s.cycles.samples=16;s.cycles.use_denoising=False;s.render.filepath=str(R/f'v{ver}-crown-profile-85mm-16spp.png')
(R/f'ray-camera-study-v{ver}.json').write_text(json.dumps({'actual_lights':lights,'actual_perspective_lens_mm':d.lens,'actual_focus_distance_m':d.dof.focus_distance,'actual_fstop':d.dof.aperture_fstop,'actual_source_master':'V'+ver,'geometry_material_and_master_unchanged':True,'purpose':'alternative physical lighting and framing study, not geometry proof','draft_not_accepted':True},indent=2))

import collections
dg=bpy.context.evaluated_depsgraph_get();frame=d.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);zz=frame[0].z
regions={'upper_crown':(405,99,585,162),'flat_side':(410,146,570,215),'front_curve':(535,137,599,277),'control_face':(520,365,575,491),'control_ear':(275,265,438,400)}
res=[];counts={};names=set()
for tag,(x1,y1,x2,y2)in regions.items():
 hits=collections.Counter()
 for yy in range(y1,y2,3):
  for xx in range(x1,x2,3):
   q=Vector((xmin+(xx+.5)/780*(xmax-xmin),ymin+(1-(yy+.5)/960)*(ymax-ymin),zz))
   direction=(c.matrix_world.to_quaternion()@q).normalized()
   hit,loc,norm,idx,obj,mat=s.ray_cast(dg,c.location,direction,distance=5.)
   if hit:hits[obj.name]+=1;names.add(obj.name);res.append({'region':tag,'pixel':[xx,yy],'object':obj.name,'world_hit':list(loc)})
 counts[tag]=dict(hits)
print(counts,flush=True)
# Actual world geometry of all hit hair and related visible hair objects.
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
items={}
for o in hair.all_objects:
 if o is None:continue
 bb=[o.matrix_world@Vector(v) for v in o.bound_box]
 if max(v.z for v in bb)<.17 or min(v.y for v in bb)>.08:continue
 keys=o.data.shape_keys
 items[o.name]={'type':o.type,'bounds':[[min(p[i] for p in bb) for i in range(3)],[max(p[i]for p in bb) for i in range(3)]],'shape_keys':[(k.name,k.value)for k in keys.key_blocks] if keys else [],'native_count':len(o.data.vertices)if o.type=='MESH'else len(o.data.splines),'loops':len(o.data.loops)if o.type=='MESH'else 0,'uv_layers':list(o.data.uv_layers.keys())if o.type=='MESH'else [],'materials':[m.name if m else '' for m in o.data.materials]}
(R/f'crown-rays-v{ver}.json').write_text(json.dumps({'regions':regions,'counts':counts,'hits':res,'actual_hair_objects':items},indent=2))
