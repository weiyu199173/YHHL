import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v99.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Reference figure has relaxed three-quarter side-visible hands with fingers curved inward, not a frontal spread glove.
# Common skin and costume component deformation about actual existing wrist pose. Original anatomy and plates retained.
def warp(P,sg):
 p=Vector(P);c=Vector((sg*.2739631028,-.0383236573,-.5472935671))
 w=smooth((-.537-p.z)/.060)
 # Additional wrist roll towards lateral visibility, gradual through sleeve cuff.
 angle=sg*math.radians(32)*w
 q=c+Matrix.Rotation(angle,3,'Z')@(p-c)
 # Soft digit curl graded distal to the knuckles. Warping all glove surfaces consistently prevents separation.
 bend=smooth((-.592-p.z)/.077)
 q+=Vector((-sg*.86,.52,.21))*(.0175*bend)
 # Slightly gather distal digits around the hand's own narrow lateral axis, no collapsed segments.
 center=c+Vector((-sg*.009,.006,-.086))
 later=Vector((sg*.42,.91,0)).normalized()
 q-=later*((q-center).dot(later)*.075*bend)
 return q
stats={};n=0;mx=0
for v in body.data.vertices:
 p=body.matrix_world@v.co
 if abs(p.x)<.196 or not -.766<p.z<-.537:continue
 q=warp(p,1 if p.x>0 else -1)
 if (q-p).length>.000035:n+=1;mx=max(mx,(q-p).length);v.co=body.matrix_world.inverted()@q
body.data.update()
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['09 '+label+' glove and individual finger panels'];counts={}
 for o in col.objects:
  if o.hide_render or o.type not in ('MESH','CURVE'):continue
  inv=o.matrix_world.inverted();cnt=0
  if o.type=='MESH':
   if o.data.users>1:o.data=o.data.copy()
   for v in o.data.vertices:
    p=o.matrix_world@v.co
    if not -.766<p.z<-.537:continue
    q=warp(p,sg)
    if (q-p).length>.000035:v.co=inv@q;cnt+=1
   o.data.update()
  else:
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3])
     if not -.766<p.z<-.537:continue
     q=warp(p,sg)
     if (q-p).length>.000035:v.co=(*(inv@q),1);cnt+=1
  if cnt:counts[o.name]=cnt
 stats[tag]=counts
assert n>400 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v100-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v100.blend'),compress=True)
(R/'relaxed-hands-study-v100.json').write_text(json.dumps({'actual_anatomical_vertices_changed':n,'maximum_displacement_mm':mx*1000,'additional_wrist_roll_degrees':32,'digit_curl_max_mm':17.5,'actual_distinct_glove_panel_changes':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V100 actual natural glove form inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(-.27,-.9,-.613);cam.rotation_euler=(Vector((-.27,-.025,-.613))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.24;s.camera=cam;s.render.resolution_x=750;s.render.resolution_y=950;s.cycles.samples=32;s.render.filepath=str(R/'v100-hand.png');bpy.ops.render.render(write_still=True)
