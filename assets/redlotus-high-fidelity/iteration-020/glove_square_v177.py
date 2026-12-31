import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v176.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def mat(name,c,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
border=mat('V177 satin dark glove inset border',(.070,.084,.096),.57,.35)
face=mat('V177 graphite square cosmetic dorsal glove face',(.018,.026,.033),.42,.39)
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return t
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 old=s.objects[tag+' V101 actually fitted graphite central glove inset'];o=s.objects[tag+' V32 exact-anatomy dorsal scarlet glove plate'];assert not old.hide_render and not o.hide_render;col=o.users_collection[0];T=tree(o)
 # The actual source side glove shows a red surround with a nearly square charcoal inset, rather
 # than the old elongated oval center. Fit an independent rounded-square inlay on original plate.
 def patch(name,ry,rz,offset,material):
  K=80;J=15;V=[];F=[];cy=-.029;cz=-.578;direction=Vector((-sg,0,0));p,n,k,d=T.ray_cast(Vector((sg*.75,cy,cz)),direction);assert p is not None
  V.append(p+Vector((sg*offset,0,0)));minimum=1
  for j in range(1,J+1):
   t=j/J
   for k in range(K):
    a=math.tau*k/K;Y=math.copysign(abs(math.cos(a))**.57,math.cos(a));Z=math.copysign(abs(math.sin(a))**.57,math.sin(a));y=cy+ry*t*Y;z=cz+rz*t*Z
    q,n,i,d=T.ray_cast(Vector((sg*.75,y,z)),direction);assert q is not None,(tag,name,y,z)
    n=n.normalized()
    if n.dot(-direction)<0:n=-n
    minimum=min(minimum,n.dot(-direction));V.append(q+n*offset)
  for k in range(K):F.append((0,1+k,1+(k+1)%K))
  for j in range(J-1):
   for k in range(K):
    a=1+j*K+k;b=1+j*K+(k+1)%K;F.append((a,b,b+K,a+K))
  if sg<0:F=[tuple(reversed(f)) for f in F]
  me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(material)
  for f in me.polygons:f.use_smooth=True
  sol=ob.modifiers.new('thin cosmetic sheet','SOLIDIFY');sol.thickness=.0006;sol.offset=0;be=ob.modifiers.new('small edge bevel','BEVEL');be.width=.00025;be.segments=3
  return {'actual_support_vertices':len(V),'minimum_actual_outward_normal':minimum,'offset_mm':offset*1000}
 stats[tag]=[patch(tag+' V177 independent fitted graphite border of dorsal glove',.015,.015,.00085,border),patch(tag+' V177 independent square dorsal glove inset',.0127,.0127,.0015,face)]
 hide(old)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v177-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v177.blend'),compress=True);(R/'glove-square-study-v177.json').write_text(json.dumps({'actual_new_supported_independent_inlays':stats,'old_oval_inset_per_side_archived':True,'actual_original_glove_shells_and_finger_plates_unchanged':True,'draft_not_accepted':True},indent=2))
