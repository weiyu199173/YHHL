import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v190.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Real V189 profile-ray inventory (spike at actual y=.075–.083,z=.282m)
# confirms which existing independent strands and cores form the residual pointed root.
# Reposition the actual matching fibers and volumes coherently toward the crown,
# slightly widen the base, and fade before the falling ponytail length.
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def field(p):
 x,y,z=p
 if y<.045 or y>.135 or z<.230 or z>.31:return Vector()
 w=sm((y-.045)/.020)*sm((.135-y)/.035)*g(y,.082,.035)*sm((z-.230)/.037)*g(z,.280,.024)*g(x,0,.05)
 return Vector((math.copysign(.0027*w*sm(abs(x)/.017),x),-.0050*w,-.0100*w))
names=('V25 high gathered individually tapering wavy lock','V25 loose long individual strand wave','V39 independent rear wave fibers family','V17 separately sculpted long wavy ponytail lock','V113 physical rear','V113 natural separate rear','V165 independent rear flowing supported burgundy lock')
total=0;mx=0;stats={}
for o in col.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in names):continue
 M=o.matrix_world;I=M.inverted();n=0
 def apply(p):
  global mx
  q=M@p;d=field(q)
  if d.length<.00003:return None
  mx=max(mx,d.length);return I@(q+d)
 if o.type=='MESH':
  for v in o.data.vertices:
   p=apply(v.co)
   if p is not None:v.co=p;n+=1
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=apply(Vector(v.co[:3]))
    if p is not None:v.co=(*p,1);n+=1
 if n:stats[o.name]=n;total+=n
assert total>10000 and mx<.013
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v191-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v191.blend'),compress=True)
(R/'rear-root-contour-study-v191.json').write_text(json.dumps({'actual_changed_points':total,'actual_changed_hair_objects':len(stats),'actual_max_displacement_mm':mx*1000,'actual_per_object_counts':stats,'original_front_scalp_head_and_ornaments_unchanged':True,'draft_not_accepted':True},indent=2))
