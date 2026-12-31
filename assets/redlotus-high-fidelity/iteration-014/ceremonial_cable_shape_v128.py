import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v127.blend'));s=bpy.context.scene
# Four nonfunctional decorative crown paths are independent in the model. Keep the real old endpoints
# and attachment direction unchanged, while adding more asymmetrical oval sweep inspired by the artwork.
names=['High elegant upper loop','Wide diagonal rear loop','Lower loose diagonal sweep','Opposite deep wrap']
stats={}
for i,name in enumerate(names):
 ob=s.objects[name];sp=ob.data.splines[0];assert sp.type=='BEZIER';P=sp.bezier_points;M=ob.matrix_world;inv=M.inverted();orig=[M@v.co for v in P];maxd=0;changed=0
 for j,v in enumerate(P):
  t=j/(len(P)-1)
  if j<2 or j>=len(P)-2:continue
  w=math.sin(math.pi*t)**1.5
  x,y,z=orig[j]
  if i==0:d=Vector((.004*math.sin(math.tau*t),.005*w,.018*w+.005*math.sin(math.tau*t)))
  elif i==1:d=Vector((.005*math.sin(math.tau*t),.010*w,-.012*w+.025*math.sin(math.tau*t)))
  elif i==2:d=Vector((-.006*math.sin(math.tau*t),.013*w,-.035*w+.008*math.sin(math.tau*t)))
  else:d=Vector((.006*math.sin(math.tau*t),-.005*w,-.019*w-.025*math.sin(math.tau*t)))
  v.co=inv@(orig[j]+d);v.handle_left_type=v.handle_right_type='AUTO';maxd=max(maxd,d.length);changed+=1
 assert (M@P[0].co-orig[0]).length<1e-7 and (M@P[-1].co-orig[-1]).length<1e-7
 stats[name]={'changed_real_bezier_points':changed,'max_displacement_mm':maxd*1000,'endpoints_unchanged':True,'first_adjacent_points_unchanged':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v128-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v128.blend'),compress=True)
(R/'crown-sweep-study-v128.json').write_text(json.dumps({'actual_decorative_crown_paths':stats,'draft_not_accepted':True},indent=2))
