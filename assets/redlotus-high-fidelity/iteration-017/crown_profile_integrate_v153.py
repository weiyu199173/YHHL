import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v152.blend'));s=bpy.context.scene
col=bpy.data.collections['03 Round headphones and crown decorative cables'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Actual V150 profile rays identified the older stacking as the visually dominant source:
# Floating silver tabs, old backing, and three old step brackets. Isolate duplicates, preserve actual band.
prefixes=('Crown independent silver mounting plate','Crown small red indicator','Crown layered dark trim','Floating silver decorative headgear tab','Crown red socket','Crown rivet bright')
tokens=('headband layered anodized side bracket','bright inlaid headband edge','rear bracket fine circular red indicator','rear tiny decorative screw','crown fine dark inset visual rail','tiny silver crown edge','tiny red status point','crown fastener micro detail','V58 gently arched crown decorative shell')
old=[o for o in col.objects if not o.hide_render and (o.name.startswith(prefixes) or any(k in o.name for k in tokens))]
assert len(old)>50,len(old)
for o in old:hide(o)
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in [s.objects['Curved headband'],s.objects['V17 true fitted continuous hair base cap']]:
 ev=o.evaluated_get(dg);m=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in m.vertices);F.extend(tuple(i+j for j in p.vertices) for p in m.polygons);ev.to_mesh_clear()
T=BVHTree.FromPolygons(V,F);stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 # Actual side-support intersection, at center of mid-height old plaque group.
 p,n,k,d=T.ray_cast(Vector((sg*.5,-.0005,.270)),Vector((-sg,0,0)));assert p is not None and .04<sg*p.x<.13,list(p)
 outward=Vector((sg*.94,0,.34)).normalized();u=Vector((0,sg*.88,-sg*.42));u=(u-outward*u.dot(outward)).normalized();v=outward.cross(u).normalized()
 B=Matrix((u,v,outward)).transposed().to_4x4()
 A=Matrix.Translation(p+outward*.0045)@B@Matrix.Diagonal((.88,.90,1,1))
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/crown-profile-v153.glb'));new=[o for o in s.objects if o not in before];parts=[]
 for o in new:
  if o.type!='MESH':continue
  name=o.name;M=o.matrix_world.copy();o.parent=None;o.matrix_world=A@M;o.name=tag+' V153 independent thin profile crown cosmetic clip | '+name
  for c in tuple(o.users_collection):c.objects.unlink(o)
  col.objects.link(o);parts.append(o)
 for o in new:
  if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 assert len(parts)==7
 bpy.context.view_layer.update()
 # For actual imported vertices on the backing, measure radial separation from actual hair/band support.
 base=next(o for o in parts if o.name.endswith('support'));clearances=[]
 for vv in base.data.vertices:
  q=base.matrix_world@vv.co;h,nn,ii,dd=T.ray_cast(q+outward*.06,-outward)
  if h is not None:clearances.append((q-h).dot(outward))
 assert clearances
 min_gap=min(clearances);shift=max(0,-min_gap+.0008)
 assert shift<.010,(tag,shift)
 for o in parts:o.location+=outward*shift
 stats[tag]={'actual_independent_mesh_parts':len(parts),'actual_real_band_hair_support':list(p),'actual_radial_base_clearance_samples':len(clearances),'additional_clearance_mm':shift*1000,'minimum_after_mm':(min_gap+shift)*1000}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v153-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v153.blend'),compress=True)
(R/'crown-profile-study-v153.json').write_text(json.dumps({'archived_old_visually_redundant_crown_objects':len(old),'old_names':[o.name for o in old],'sides':stats,'true_profile_ray_study':'profile-ray-study-v150.json','original_curved_headband_and_round_earcups_preserved':True,'draft_not_accepted':True},indent=2))
