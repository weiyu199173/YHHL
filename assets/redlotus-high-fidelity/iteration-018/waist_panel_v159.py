import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v158.blend'));s=bpy.context.scene;gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];ob=s.objects['V24 independent dark angled front waist panel'];me=gar.data
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
# Shorten the overlong geometric lower black costume panel and revise edge color of the original
# flexible garment surface. Original red fabric colors sampled from nearby existing garment geometry.
dg=bpy.context.evaluated_depsgraph_get();ev=gar.evaluated_get(dg);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear()
def hit(x,z):
 p,n,i,d=T.ray_cast(Vector((x,-.8,z)),Vector((0,1,0)));return p
inv=ob.matrix_world.inverted();maxd=0;num=0;miss=0
for v in ob.data.vertices:
 p=ob.matrix_world@v.co;t=smooth((-.456-p.z)/.136);x=p.x*(1-.055*t);z=p.z+.014*t
 h0=hit(p.x,p.z);h1=hit(x,z)
 if h0 is None or h1 is None:miss+=1;continue
 off=max(-.014,min(.001,p.y-h0.y));q=Vector((x,h1.y+off,z));v.co=inv@q;num+=1;maxd=max(maxd,(q-p).length)
assert num>100 and miss<len(ob.data.vertices)*.04,(num,miss,len(ob.data.vertices));ob.data.update()
# Measured original garment dark-boundary width (m) from true front surface sample rows, not source pixel texture.
bounds=[(-.640,0),(-.630,.004),(-.600,.033),(-.570,.052),(-.540,.068),(-.510,.085),(-.480,.110),(-.450,.145)]
def width(z):
 if z<=bounds[0][0]:return 0
 if z>=bounds[-1][0]:return bounds[-1][1]
 for (a,x),(b,y) in zip(bounds,bounds[1:]):
  if a<=z<=b:return x+(y-x)*(z-a)/(b-a)
 return 0
at=me.color_attributes['CostumeColor'];red=[]
for v in me.vertices:
 x,y,z=v.co;c=at.data[v.index].color
 if -.64<z<-.50 and .09<abs(x)<.14 and y<-.025 and c[0]>.25 and c[0]>3*c[1]:red.append(tuple(c))
assert len(red)>100
C=[sum(c[k] for c in red)/len(red) for k in range(4)];changed=0
for v in me.vertices:
 x,y,z=v.co
 if not -.645<z<-.49 or y>-.021 or abs(x)>.11:continue
 c=at.data[v.index].color
 if c[0]>.29 and c[0]>3*c[1]:continue
 shift=.018*smooth((-.49-z)/.125)
 target=width(z-shift)
 mix=smooth((abs(x)-target+.003)/.010)*smooth((-.021-y)/.034)*smooth((-.493-z)/.015)
 if z<-.622:mix=max(mix,smooth((-.622-z)/.012)*smooth((-.021-y)/.034))
 if mix>.03:
  at.data[v.index].color=[a*(1-mix)+b*mix for a,b in zip(c,C)];changed+=1
assert changed>100 and len(bpy.data.images)==5
s.render.filepath='//v159-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v159.blend'),compress=True)
(R/'waist-panel-study-v159.json').write_text(json.dumps({'actual_independent_costume_panel_vertices':num,'support_misses':miss,'max_movement_mm':maxd*1000,'lower_panel_raised_mm':14,'actual_flexible_suit_color_vertices_revised':changed,'existing_real_nearby_red_fabric_sample_count':len(red),'existing_nearby_red_sample_mean':C,'original_organic_body_unchanged':True,'draft_not_accepted':True},indent=2))
