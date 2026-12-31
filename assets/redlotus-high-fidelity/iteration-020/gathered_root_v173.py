import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v172.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Actual V171 true side crop and model rays identified a pointed high rear root in V39 fibers
# and the corresponding V25 gathered locks. The user's source has a round gathered root behind
# the crown rather than a pointed projecting tuft. Move actual existing matching core & fiber
# paths with one bounded spatial field, not a replacement hair/facial image or simplification.
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def field(p):
 x,y,z=p
 if y<.043 or z<.235 or z>.327:return Vector()
 w=smooth((y-.043)/.022)*G(y,.088,.047)*smooth((z-.235)/.045)*G(z,.283,.031)*G(x,0,.090)
 return Vector((math.copysign(.0025*w*smooth(abs(x)/.035),x),.0030*w,-.0130*w))
names=('V25 high gathered individually tapering wavy lock','V25 loose long individual strand wave','V39 independent rear wave fibers family','V17 separately sculpted long wavy ponytail lock','V113 physical rear','V113 natural separate rear','V165 independent rear flowing supported burgundy lock')
stats={};total=0;mx=0
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or not any(k in o.name for k in names):continue
 M=o.matrix_world;inv=M.inverted();n=0
 if o.type=='MESH':
  for v in o.data.vertices:
   p=M@v.co;d=field(p)
   if d.length>.00003:v.co=inv@(p+d);n+=1;mx=max(mx,d.length)
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=M@Vector(v.co[:3]);d=field(p)
    if d.length>.00003:v.co=(*(inv@(p+d)),1);n+=1;mx=max(mx,d.length)
 if n:stats[o.name]=n;total+=n
assert total>8000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v173-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v173.blend'),compress=True);(R/'gathered-root-study-v173.json').write_text(json.dumps({'actual_reposed_points':total,'actual_affected_objects':len(stats),'maximum_actual_movement_mm':mx*1000,'actual_object_point_counts':stats,'front_scalp_caps_and_original_crown_untouched':True,'draft_not_accepted':True},indent=2))
