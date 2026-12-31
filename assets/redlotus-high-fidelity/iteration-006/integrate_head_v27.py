import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v26.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
col=bpy.data.collections.new('V27 sculpted face ornament and rounded headset trims');s.collection.children.link(col)
def mat(n,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
silver=mat('V27 bright bevel polished titanium',(.66,.71,.77),.24,.91);steel=mat('V27 deep satin silver',(.25,.29,.33),.32,.85);dark=mat('V27 black ceramic decorative backing',(.025,.029,.036),.40,.43);red=mat('V27 dark crimson polished trim',(.39,.010,.025),.25,.60);glow=mat('V27 tiny red decorative visual glint',(.86,.005,.013),.23,.13,2.2)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def tube(n,P,r,m,cyclic=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyclic
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine bevel','BEVEL');be.width=min(d*.24,.0007);be.segments=4;return o
def box(n,p,size,m,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Small bevel','BEVEL');be.width=min(size)*.24;be.segments=4;o.modifiers.new('Normal','WEIGHTED_NORMAL');return o
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def mount(path,name,Mx):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/path));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new(name);s.collection.children.link(cl);count=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Mx@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  cl.objects.link(o);count+=1
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 return count
bt=tree(body)
# Replace simple colored forehead disc with actual ten separately-authored Bob geometry pieces.
p,n,k,d=bt.ray_cast(Vector((.0103,-1,.2202)),Vector((0,1,0)))
assert p is not None
axis=Vector((0,-1,.13)).normalized()
p=p+axis*.0017
Mx=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()
count=mount('forehead-medallion-v27.glb','V27 separate forehead medallion',Mx)
assert count==10
for o in s.objects:
 if o.name.startswith(('Forehead marker','Forehead cyan core','Fine red forehead ring')):o.hide_render=True;o.hide_viewport=True
# Fit visible silver perimeter in front and back on actual round earcup surfaces; no square substitute.
rims=0;parts=0
for sg,tag in [(1,'R'),(-1,'L')]:
 for side,prefix in [(-1,''),(1,'rear matching ')]:
  shell=s.objects.get(tag+' independent round earcup | '+prefix+'silver_crescent')
  if shell is None:continue
  tr=tree(shell);vertices=[shell.matrix_world@Vector(v) for v in shell.bound_box]
  a=min(sg*q.x for q in vertices);b=max(sg*q.x for q in vertices);l=min(q.z for q in vertices);h=max(q.z for q in vertices)
  # Use actual raycast at each row, two gently tapering faces following rounded curvature.
  frontpoints=[];backpoints=[]
  def at(x,z,offset=.0010):
   p,n,k,d=tr.ray_cast(Vector((sg*x,side*.40,z)),Vector((0,-side,0)))
   return None if p is None else p+Vector((0,side*offset,0))
  for z in np.linspace(l+.0019,h-.0019,90):
   taper=(1-((z-(l+h)/2)/((h-l)/2))**2)
   aa=a+.0024+.0025*(1-taper);bb=b-.0021-.0025*(1-taper)
   p=at(aa,z);q=at(bb,z)
   if p is not None and q is not None:frontpoints.append(p);backpoints.append(q)
  if len(frontpoints)>20:
   endpoint=frontpoints+backpoints[::-1]
   tube(tag+' refined rounded silver ' + ('front' if side<0 else 'rear')+' perimeter raised chamfer',endpoint,.00077,silver,True)
   rims+=1
   # Detail dark edge on outer face plus tiny metal pinheads on actual curved surface.
   tube(tag+' fine graphite edge on round silver housing '+str(side),[q+Vector((sg*.0017,0,0)) for q in backpoints],.00060,steel)
   for i,(u,z) in enumerate([(.27,.22),(.72,.20),(.29,.79),(.70,.79)]):
    p=at(a+(b-a)*u,l+(h-l)*z,.0015)
    if p is not None:disk(tag+' silver housing tiny countersunk accent '+str(side)+' '+str(i),p,.00125,.0017,steel,(0,side,0));parts+=1
  # Bright brushed surface variation: add separate new material on actual crescent only, retain original geometry.
  m=shell.data.materials[0];m=m.copy();m.name=tag+' V27 satin earcup curved silver';shell.data.materials[0]=m;bshader=m.node_tree.nodes.get('Principled BSDF')
  bshader.inputs['Roughness'].default_value=.26;bshader.inputs['Metallic'].default_value=.88
  # remove excessively flat dark tint by bright silver metal only, geometry remains.
  if not bshader.inputs['Base Color'].is_linked:bshader.inputs['Base Color'].default_value=(.61,.66,.70,1)
 # Small asymmetric optical-looking decorative collar and crown glints, only ornamental forms.
 # Actual top bracket coordinates fit existing headband. Short independent silver rails, decorative ends.
 for i,(x,z,ang) in enumerate([(.085,.252,.48),(.066,.282,.72),(.042,.299,1.0)]):
  q=Vector((sg*x,-.006,z))
  # tapered cosmetic trim along existing visual headband curvature, not an extra apparatus.
  p2=q+Vector((sg*.012*math.cos(ang),-.008,.012*math.sin(ang)))
  p3=p2+Vector((sg*.006,-.002,.009))
  tube(tag+' independently beveled slender crown trim '+str(i),[q,p2,p3],.00135,silver)
  tube(tag+' fine alternate crown crimson edge '+str(i),[q+Vector((0,.003,.001)),p2+Vector((0,.003,.001)),p3+Vector((0,.003,.001))],.00062,red)
  disk(tag+' minute crown red accent '+str(i),p2,.0018,.0013,glow,(0,-1,0))
# Existing large red cables remain unchanged. New medallion + round silver trim are visibly separate geometry.
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
bpy.data.orphans_purge(do_recursive=True)
s.render.filepath=str(R/'v27-portrait.png');s.cycles.samples=48;s.cycles.use_denoising=True
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v27.blend'),compress=True)
(R/'head-study-v27.json').write_text(json.dumps({'bob_forehead_medallion_meshes':count,'true_round_silver_curved_trim_faces':rims,'tiny_fastener_decorative_discs':parts,'new_extra_objects':len(col.objects),'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
