import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v187.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Real V186 side image shows an overprojecting pompadour. Actual inventory identified the
# most anterior V67/V39 fibers and corresponding modeled ridges at y=-.139m z=.26m.
# Compress only excess anterior crest and fade before forehead hairline, with the same
# smooth field on physical locks and associated strands. Keep true independent hair parts.
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def field(p):
 x,y,z=p
 if y>=-.113 or z<.218 or z>.325:return Vector()
 w=sm((z-.218)/.033)*sm((.325-z)/.020)
 dy=min(.0145,.59*max(0,-y-.113))*w
 dz=-.0023*sm((-y-.113)/.020)*w
 return Vector((0,dy,dz))
stats={};counts={'mesh':0,'curve':0};mx=0;before=1;after=1
for o in col.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 bb=[o.matrix_world@Vector(p) for p in o.bound_box]
 if min(p.y for p in bb)>=-.113 or max(p.z for p in bb)<.218:continue
 M=o.matrix_world;I=M.inverted();n=0
 def apply(p):
  global before,after,mx
  q=M@p;d=field(q)
  if .218<q.z<.325:before=min(before,q.y);after=min(after,(q+d).y)
  if d.length<.00002:return None
  mx=max(mx,d.length);return I@(q+d)
 if o.type=='MESH':
  for v in o.data.vertices:
   q=apply(v.co)
   if q is not None:v.co=q;n+=1
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    q=apply(Vector(v.co[:3]))
    if q is not None:v.co=(*q,1);n+=1
 if n:stats[o.name]=n;counts['mesh' if o.type=='MESH' else 'curve']+=n
print('MEASURED',counts,len(stats),before,after,mx,flush=True)
assert sum(counts.values())>15000 and after-before>.006 and mx<.016
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v188-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v188.blend'),compress=True)
(R/'swept-crest-volume-study-v188.json').write_text(json.dumps({'actual_changed_points_by_type':counts,'actual_changed_object_count':len(stats),'actual_frontmost_crest_y_before_m':before,'actual_frontmost_crest_y_after_m':after,'actual_max_movement_mm':mx*1000,'actual_object_point_counts':stats,'skin_and_helmet_geometry_unchanged':True,'draft_not_accepted':True},indent=2))
