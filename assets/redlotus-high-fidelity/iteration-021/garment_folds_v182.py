import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v181.blend'));s=bpy.context.scene;ob=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=ob.data;at=me.color_attributes['CostumeColor'];finish=me.color_attributes['V152ActualFabricFinish']
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
# User's original torso/sleeve reference shows restrained, glossy fabric folds near the red elbow
# and upper jacket seam, rather than only broad smooth shading. Actual flexible garment surface
# normals, existing material fields; no source image projection or change to underlying anatomy.
N=[v.normal.copy() for v in me.vertices];stats={'sleeve':0,'jacket':0};mx=0;shade=0
for v,n in zip(me.vertices,N):
 x,y,z=v.co;X=abs(x);c=at.data[v.index].color
 if c[0]<.105 or c[0]<2.2*c[1]:continue
 sg=1 if x>=0 else -1
 # Keep hard elbow joint and cuff support area unchanged; shape actual exposed red fabric only.
 arm=smooth((X-.150)/.035)*smooth((.278-X)/.034)*smooth((z+.300)/.027)*smooth((-.150-z)/.030)
 arm*=.72+.28*G(y,-.028,.055)
 d0=.0024*G(z,-.234-.28*(X-.205)+sg*.002,.0065)-.00067*G(z,-.242-.28*(X-.205)+sg*.002,.0045)
 d0+=.0022*G(z,-.260+.22*(X-.205),.0056)-.00060*G(z,-.267+.22*(X-.205),.0045)
 d0+=.0013*G(z,-.281-.22*(X-.205),.0052)
 # Diagonal natural tension folds on jacket surface, not floating decorative stripes.
 chest=smooth((-.045-y)/.050)*smooth((X-.023)/.023)*smooth((.115-X)/.023)*G(z,-.106,.047)
 zline=-.085-.36*(X-.045)+sg*.003
 d1=.0021*G(z,zline,.0055)-.00045*G(z,zline-.007,.0045)
 zline2=-.128+.22*(X-.05)-sg*.003
 d1+=.00175*G(z,zline2,.0060)-.00043*G(z,zline2-.008,.0045)
 D=arm*d0+chest*d1
 if abs(D)>.00006:
  v.co+=n*D;mx=max(mx,abs(D));stats['sleeve' if abs(arm*d0)>abs(chest*d1) else 'jacket']+=1
  q=list(finish.data[v.index].color);q[0]=max(0,min(1,q[0]+(D<0)*.04-(D>0)*.025));finish.data[v.index].color=q;shade+=1
assert stats['sleeve']>100 and stats['jacket']>100
me.update();assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v182-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v182.blend'),compress=True);(R/'garment-fold-study-v182.json').write_text(json.dumps({'actual_garment_surface_vertices':stats,'maximum_actual_displacement_mm':mx*1000,'actual_local_finish_vertices':shade,'underlying_body_and_rigid_armor_unchanged':True,'draft_not_accepted':True},indent=2))
