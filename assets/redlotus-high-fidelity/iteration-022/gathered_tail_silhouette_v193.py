import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v192.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Original rear reference has a concentrated high gathered tail that fans out lower down.
# V192 actual rear crop instead displays a very broad upper mass. Change true upper-tail
# cross-section coherently on existing sculpted locks and matched fine paths, without deleting
# any individual parts or deforming the separate dark scalp/hair cap and helmet.
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
names=('V25 high gathered individually tapering wavy lock','V25 loose long individual strand wave','V39 independent rear wave fibers family','V17 separately sculpted long wavy ponytail lock','V113 physical rear','V113 natural separate rear','V165 independent rear flowing supported burgundy lock')
def field(p):
 x,y,z=p
 if z<.040 or y<.030:return Vector()
 w=sm((z-.040)/.145)*sm((y-.030)/.025)
 # concentrated gathered top, smooth transition to longer free waves; soften old fan-out
 # but preserve the individual shapes, length and color of all hanging ends.
 sx=1-.41*w
 dy=-.0045*w*sm((z-.190)/.075)
 return Vector((x*(sx-1),dy,0))
total=0;mx=0;stats={};bounds={k:[0,0] for k in ['upper_before','upper_after','middle_before','middle_after']}
for o in col.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in names):continue
 M=o.matrix_world;I=M.inverted();n=0
 def apply(p):
  global mx
  q=M@p;d=field(q)
  if q.y>.050 and q.z>.19:tag='upper'
  elif q.y>.050 and .085<q.z<.15:tag='middle'
  else:tag=None
  if tag:
   for k,v in [('before',q.x),('after',(q+d).x)]:
    b=bounds[tag+'_'+k];b[0]=min(b[0],v);b[1]=max(b[1],v)
  if d.length<.000025:return None
  mx=max(mx,d.length);return I@(q+d)
 if o.type=='MESH':
  for v in o.data.vertices:
   p=apply(v.co)
   if p is not None:v.co=p;n+=1
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type=='BEZIER':
    for v in sp.bezier_points:
     p=apply(v.co)
     if p is not None:
      left=apply(v.handle_left);right=apply(v.handle_right)
      v.co=p
      if left is not None:v.handle_left=left
      if right is not None:v.handle_right=right
      n+=1
   else:
    for v in sp.points:
     p=apply(Vector(v.co[:3]))
     if p is not None:v.co=(*p,v.co[3]);n+=1
 if n:stats[o.name]=n;total+=n
widths={k:(b[1]-b[0])*1000 for k,b in bounds.items()}
print('MEASURED',total,len(stats),mx,widths,flush=True)
assert total>20000 and widths['upper_after']<.72*widths['upper_before'] and mx<.055
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v193-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v193.blend'),compress=True)
(R/'gathered-tail-silhouette-study-v193.json').write_text(json.dumps({'actual_changed_points':total,'actual_changed_objects':len(stats),'actual_max_movement_mm':mx*1000,'actual_upper_middle_tail_cross_section_widths_mm':widths,'all_existing_visible_hair_parts_retained':True,'original_scalp_front_head_helmet_unchanged':True,'draft_not_accepted':True},indent=2))
