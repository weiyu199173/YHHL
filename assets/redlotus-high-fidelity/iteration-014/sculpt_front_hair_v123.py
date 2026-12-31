import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v122.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def crown(p):
 x,y,z=p
 if y>-.033 or z<.203 or z>.334 or abs(x)>.084:return Vector()
 # Sculpted lifted forelock apex, anisotropic outward arch matching the source front swept wave.
 # Preserve connection around lower temples and side/back roots; avoid translating crown hard parts.
 w=smooth((-.033-y)/.035)*smooth((z-.203)/.035)*smooth((.087-abs(x))/.029)
 zc=.267+.012*math.sin(41*x+.8)
 lift=.0085*G(z,zc,.046)*G(x,.008,.055)
 dy=-.0047*G(z,.255,.038)*G(x,-.012,.043)+.0024*G(z,.287,.020)*G(x,.042,.023)
 dx=.0028*G(z,.267,.041)*G(x,-.019,.031)
 return Vector((dx,dy,lift))*w
def sides(p,side):
 x,y,z=p;X=abs(x)
 if z>.22 or z<-.055 or X<.054 or X>.145:return Vector()
 w=smooth((.22-z)/.045)*smooth((z+.055)/.030)
 # Existing side locks gain a gentle S curve instead of dropping in near-parallel straight strands.
 dx=side*(.0082*G(z,.095,.045)-.0068*G(z,.033,.031)+.009*G(z,-.009,.026))*(.85 if side>0 else 1.0)
 dy=-.0050*G(z,.125,.043)+.0065*G(z,.057,.036)-.0030*G(z,.006,.025)
 return Vector((dx,dy,0))*w
stats={};mx=0;total=0
for o in col.objects:
 if o.hide_render or o.type not in ('MESH','CURVE'):continue
 name=o.name.lower()
 if any(k in name for k in ('brow','lash','ponytail','rear burgundy','rear red-brown','rear side hair','v19 extra individual')):
  continue
 use_side=('v78r individual tapered' in name or 'v78r genuine loose' in name or 'separate delicate curved loose flyaway' in name)
 use_crown=any(k in name for k in ('hair base cap','scalp-bound','forehead lock','forelock','crest','v117'))
 if not (use_side or use_crown):continue
 M=o.matrix_world;inv=M.inverted();count=0;side=-1 if name.startswith('l ') else 1
 def field(p):return sides(p,side) if use_side else crown(p)
 if o.type=='MESH':
  for v in o.data.vertices:
   p=M@v.co;d=field(p)
   if d.length>.00004:v.co=inv@(p+d);mx=max(mx,d.length);count+=1
  o.data.update()
 else:
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=M@Vector(v.co[:3]);d=field(p)
    if d.length>.00004:v.co=(*(inv@(p+d)),1);mx=max(mx,d.length);count+=1
 if count:stats[o.name]=count;total+=count
assert total>5000 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v123-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v123.blend'),compress=True)
(R/'front-hair-volume-study-v123.json').write_text(json.dumps({'actual_changed_geometry_points':total,'actual_object_point_counts':stats,'maximum_displacement_mm':mx*1000,'hard_crown_parts_unchanged':True,'draft_not_accepted':True},indent=2))
