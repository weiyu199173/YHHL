import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v169.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def mat(name,c,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
silver=mat('V170 satin pale shoulder cosmetic cap',(.68,.72,.75),.71,.32)
dark=mat('V170 fine graphite shoulder inset surround',(.026,.030,.038),.35,.46)
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return t
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 o=next(x for x in s.objects if not x.hide_render and x.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'));col=o.users_collection[0];T=tree(o)
 old=[x for x in s.objects if not x.hide_render and x.name.startswith(tag+' ') and any(k in x.name for k in ('V124 smooth silver upper shoulder insert','V124 graphite top shoulder welt'))]
 assert len(old)==3,len(old)
 # Source original top cap is a compact smooth pale rounded corner plate, with a dark fine border,
 # not an irregular heavily reflective lump. Fit all actual points to red curved shell by top rays.
 def patch(name,rx,ry,offset,material):
  K=100;J=19;V=[];F=[];normal_min=1
  # True support center near prior silver cap, actual model shell bounds and source silhouette.
  cx=sg*.167;cy=.020
  p,n,k,d=T.ray_cast(Vector((cx,cy,.25)),Vector((0,0,-1)));assert p is not None
  V.append(p+n.normalized()*offset)
  for j in range(1,J+1):
   t=j/J
   for k in range(K):
    a=math.tau*k/K;X=math.copysign(abs(math.cos(a))**.72,math.cos(a));Y=math.copysign(abs(math.sin(a))**.72,math.sin(a));x=cx+sg*rx*t*X;y=cy+ry*t*Y
    q,n,i,d=T.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)));assert q is not None,(tag,name,x,y)
    n=n.normalized()
    if n.z<0:n=-n
    normal_min=min(normal_min,n.z);V.append(q+n*offset)
  for k in range(K):F.append((0,1+k,1+(k+1)%K))
  for j in range(J-1):
   for k in range(K):
    a=1+j*K+k;b=1+j*K+(k+1)%K;F.append((a,b,b+K,a+K))
  me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(material)
  for f in me.polygons:f.use_smooth=True
  so=ob.modifiers.new('independent rounded cosmetic sheet thickness','SOLIDIFY');so.thickness=.0007;so.offset=0;be=ob.modifiers.new('tiny edge bevel','BEVEL');be.width=.00035;be.segments=3
  return {'actual_supported_vertices':len(V),'minimum_real_surface_up_normal':normal_min,'actual_normal_offset_mm':offset*1000}
 stats[tag]=[patch(tag+' V170 real rounded top shoulder dark surround',.0165,.0205,.0008,dark),patch(tag+' V170 real rounded top shoulder silver inset',.0145,.0185,.0015,silver)]
 for x in old:hide(x)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v170-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v170.blend'),compress=True);(R/'shoulder-top-inset-study-v170.json').write_text(json.dumps({'actual_independent_surface_panels':stats,'old_three_upper_insert_and_welts_per_side_archived':True,'original_red_cap_and_lower_silver_trim_preserved':True,'draft_not_accepted':True},indent=2))
