import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v175.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return t
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 o=s.objects[tag+' long fitted brushed outer forearm accent'];col=o.users_collection[0];T=tree(o);direction=Vector((-sg,0,0));z0=-.464
 # True side-facing silver plate slice centers. Fit original separate cosmetic medallion and
 # decorative bars on this actual curved plate, not on the unrelated front overlay or arm body.
 P=[o.matrix_world@Vector(p) for p in o.bound_box];y0=min(p.y for p in P);y1=max(p.y for p in P)
 slices=[]
 for j in range(101):
  z=z0-.015+.060*j/100;ys=[]
  for k in range(161):
   y=y0+(y1-y0)*k/160;p,n,i,d=T.ray_cast(Vector((sg*.75,y,z)),direction)
   if p is not None:ys.append(y)
  assert len(ys)>10,(tag,z,len(ys));slices.append((z,(ys[0]+ys[-1])/2,ys[-1]-ys[0]))
 def mid(z):
  t=(z-slices[0][0])/(slices[-1][0]-slices[0][0])*(len(slices)-1);j=min(len(slices)-2,max(0,int(t)));f=t-j;return slices[j][1]*(1-f)+slices[j+1][1]*f
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/forearm-inlay-v176.glb'));new=[ob for ob in s.objects if ob not in before];parts=[]
 for ob in new:
  if ob.type!='MESH':continue
  name=ob.name;M=ob.matrix_world.copy();count=0;miss=0;out=[]
  for v in ob.data.vertices:
   local=M@v.co;z=z0+local.y*.96;y=mid(z)+sg*local.x*.88;p,n,i,d=T.ray_cast(Vector((sg*.75,y,z)),direction)
   if p is None:miss+=1;continue
   q=p+Vector((sg*(.00115+local.z*.75),0,0));out.append(q);count+=1
  assert miss==0,(tag,name,miss,count)
  ob.parent=None;ob.matrix_world=Matrix.Identity(4)
  for v,p in zip(ob.data.vertices,out):v.co=p
  ob.data.update();ob.name=f'{tag} V176 independent conformal Bob forearm cosmetic inlay | '+name
  for c in tuple(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);parts.append({'name':ob.name,'actual_supported_vertices':count,'actual_support_misses':miss})
 for ob in new:
  if ob.type!='MESH' and ob.name in bpy.data.objects:bpy.data.objects.remove(ob,do_unlink=True)
 assert len(parts)==8
 stats[tag]={'actual_plate':o.name,'actual_independent_parts':parts,'actual_slice_width_min_mm':min(p[2] for p in slices)*1000,'zero_support_misses':True}
# True scene-side ray visibility at new decorative disc center; do not equate import with visibility.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for sg,tag in [(1,'R'),(-1,'L')]:
 o=s.objects[tag+' long fitted brushed outer forearm accent'];target=next(x for x in s.objects if x.name.startswith(tag+' V176 independent conformal Bob forearm cosmetic inlay') and x.name.endswith('disc'));p=sum((target.matrix_world@Vector(v) for v in target.bound_box),Vector())/8
 hit,q,n,idx,ob,M=s.ray_cast(dg,Vector((sg*.8,p.y,p.z)),Vector((-sg,0,0)))
 stats[tag]['actual_center_side_ray_hit']=ob.name if hit else None
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v176-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v176.blend'),compress=True);(R/'forearm-inlay-study-v176.json').write_text(json.dumps({'actual_sides':stats,'original_forearm_armor_and_organic_body_unchanged':True,'draft_not_accepted':True},indent=2))
