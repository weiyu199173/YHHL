import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v94.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
stats={}
# Source jacket remains red over upper-front and side chest, black only behind the separate harness and underarm waist.
# Work on the actual authored per-vertex leather pigment, not material substitution on harness or a 2D image.
for o in (body,shell):
 a=o.data.color_attributes['CostumeColor'];n=0;avg=0
 for v in o.data.vertices:
  x,y,z=v.co;X=abs(x)
  if not -.285<z<-.040 or not .037<X<.158 or y>-.020:continue
  f=smooth((-.020-y)/.040)*smooth((X-.037)/.022)*smooth((.158-X)/.026)
  w=.90*f*g(z,-.145,.080)
  if w<.04:continue
  c=Vector(a.data[v.index].color[:3])
  if c.x>.255:continue
  target=Vector((.265+.035*g(z,-.13,.054),.010,.021))
  q=c.lerp(target,w);a.data[v.index].color=(*q,1);n+=1;avg+=(q-c).length
 stats[o.name]={'material_attribute_points':n,'mean_rgb_delta':avg/max(1,n)}
assert stats[shell.name]['material_attribute_points']>100
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v95-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v95.blend'),compress=True)
(R/'chest-pigment-study-v95.json').write_text(json.dumps({'stats':stats,'independent_black_harness_unchanged':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V95 actual torso color inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.80,-.74,.05);cam.rotation_euler=(Vector((0,-.01,-.20))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.70;s.camera=cam
s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v95-torso.png');bpy.ops.render.render(write_still=True)
