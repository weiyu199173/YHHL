import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v133.blend'));s=bpy.context.scene
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def G(x,c,w):return math.exp(-((x-c)/w)**2)
stats={}
# Actual rear render ray hit showed the broad black patch is the flexible suit itself, not a separate harness.
# Source red upper sleeves continue up behind shoulder trim, with a narrower dark side accent. Repaint only actual
# native costume vertex color field in this existing anatomical region; all separate harness/shoulder objects untouched.
for n in ('V38 dense anatomical sculpted flexible suit shell','Continuous organic body and flexible suit'):
 ob=s.objects[n];a=ob.data.color_attributes['CostumeColor'];count=0;max_mix=0;before=Vector();after=Vector()
 for v in ob.data.vertices:
  x,y,z=v.co;X=abs(x)
  if X<.110 or X>.241 or y<.013 or z<-.195 or z>.025:continue
  w=smooth((X-.110)/.032)*smooth((.241-X)/.028)*smooth((y-.013)/.034)*smooth((z+.195)/.047)*smooth((.025-z)/.036)
  w*=.93*G(z,-.079,.091)
  c=Vector(a.data[v.index].color[:3]);redness=c[0]/max(.02,c[1]+c[2])
  if w<.025 or c[0]>.22 and redness>3.5:continue
  target=Vector((.30,.0108,.021))
  # Preserve existing seam color variation on scarlet material; priority is dark shoulder field only.
  if redness>2.2:w*=.55
  q=c.lerp(target,w);a.data[v.index].color=(*q,1);count+=1;max_mix=max(max_mix,w);before+=c;after+=q
 stats[n]={'actual_vertex_color_points':count,'max_target_blend':max_mix,'mean_before_rgb':list(before/max(1,count)),'mean_after_rgb':list(after/max(1,count))}
assert stats['V38 dense anatomical sculpted flexible suit shell']['actual_vertex_color_points']>250 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v134-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v134.blend'),compress=True)
(R/'rear-shoulder-color-study-v134.json').write_text(json.dumps({'actual_garment_color_fields':stats,'separate_harness_and_shoulders_unchanged':True,'draft_not_accepted':True},indent=2))
