import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v161.blend'));s=bpy.context.scene;o=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=o.data;at=me.color_attributes['CostumeColor'];rough=me.color_attributes['V152ActualFabricFinish']
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def G(x,c,w):return math.exp(-((x-c)/w)**2)
# Manual source comparison: jacket and thighs have richer garnet side fields, not uniformly bright
# scarlet. Modify only real red garment vertex colors and its existing independently local finish field.
# Original packed CC0 textures, scene lights, eye/face, black panels and rigid pieces remain unchanged.
stats={'jacket':0,'thigh':0,'other':0};minimum=1;maxchange=0
for v in me.vertices:
 x,y,z=v.co;X=abs(x);c=list(at.data[v.index].color)
 if c[0]<.095 or c[0]<2.2*c[1]:continue
 # Smooth thigh field, slightly more subdued at rear/lateral surface, keep forward shine.
 leg=smooth((-.445-z)/.085)*smooth((z+.925)/.105)*smooth((.212-X)/.032)
 side=smooth((X-.075)/.070);rear=smooth((y-.015)/.05)
 jacket=G(z,-.16,.145)*smooth((.19-X)/.04)*smooth((X-.015)/.045)
 sleeve=G(z,-.22,.19)*smooth((X-.16)/.045)*smooth((.265-X)/.035)
 factor=1-leg*(.16+.075*side+.045*rear)-jacket*(.06+.072*side)-sleeve*.055
 if factor>.985:continue
 minimum=min(minimum,factor);cnew=[c[0]*factor,c[1]*(.96+.04*factor),c[2]*(.89+.11*factor),c[3]]
 at.data[v.index].color=cnew;maxchange=max(maxchange,c[0]-cnew[0])
 f=list(rough.data[v.index].color);f[0]=min(1,f[0]+.06*leg+.04*side*jacket);rough.data[v.index].color=f
 stats['thigh' if leg>.3 else 'jacket' if jacket>.2 else 'other']+=1
assert stats['thigh']>1000 and stats['jacket']>1000 and len(bpy.data.images)==5
s.render.filepath='//v162-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v162.blend'),compress=True)
(R/'fabric-tone-study-v162.json').write_text(json.dumps({'actual_costume_color_finish_points_by_area':stats,'minimum_red_channel_scale':minimum,'maximum_red_delta':maxchange,'original_rigid_armor_original_skin_and_packed_textures_unchanged':True,'draft_not_accepted':True},indent=2))
