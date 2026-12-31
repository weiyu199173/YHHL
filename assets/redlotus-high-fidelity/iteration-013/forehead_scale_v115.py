import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v114.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
bt=tree(body)
group=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('V27 separate forehead medallion')];assert len(group)==10
C=sum((center(o) for o in group),Vector())/len(group)
# Actual visual source ornament is slightly smaller relative to visible eye spacing, and a little lower toward the brow.
newx=C.x-.0011;newz=C.z-.0033
p,n,k,d=bt.ray_cast(Vector((newx,-1,newz)),Vector((0,1,0)));assert p is not None
old,n,k,d=bt.ray_cast(Vector((C.x,-1,C.z)),Vector((0,1,0)));assert old is not None
D=Vector((newx,C.y+(p.y-old.y),newz))
T=Matrix.Translation(D)@Matrix.Diagonal((.88,1,.88,1))@Matrix.Translation(-C)
for o in group:o.matrix_world=T@o.matrix_world
# Pale aquamarine center and brighter fine white arc, preserving actual ten separately editable objects.
nmat=0
for o in group:
 if not any(k in o.name.lower() for k in ('glass_base','fine_bright','decorative_cen')):continue
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  m=m.copy();m.name='V115 source-like pale cyan '+m.name;o.data.materials[i]=m;b=m.node_tree.nodes.get('Principled BSDF')
  c=b.inputs['Base Color'].default_value
  if 'glass_base' in o.name:
   b.inputs['Base Color'].default_value=(.115,.48,.54,1);b.inputs['Emission Color'].default_value=(.10,.48,.54,1);b.inputs['Emission Strength'].default_value=.52
  else:b.inputs['Base Color'].default_value=(*(min(1,c[j]*1.08) for j in range(3)),1)
  nmat+=1
# Move real black forehead lead endpoints gently toward new actual smaller medallion. Keep branches and free span.
pts=0
for o in s.objects:
 if o.hide_render or o.type!='CURVE' or not o.name.startswith('V69 real'):continue
 inv=o.matrix_world.inverted()
 for sp in o.data.splines:
  if sp.type!='POLY':continue
  for v in sp.points:
   q=o.matrix_world@Vector(v.co[:3]);r=(q-C).length
   if r>.035:continue
   w=max(0,min(1,(.035-r)/.025))**2
   d=(T@q-q)*w;v.co=(*(inv@(q+d)),1);pts+=1
# Cyan cheek ornament in source is a little shorter than the current visible crescent. Actual independently fitted layers
# are reprojected onto the existing skin; no image or drawn overlay.
cheeks=[o for o in face.objects if not o.hide_render and o.type=='MESH' and o.name.startswith('V53 fitted cheek inlay')];assert len(cheeks)==2
K=sum((center(o) for o in cheeks),Vector())/len(cheeks);stats={}
for o in cheeks:
 inv=o.matrix_world.inverted();npts=0
 for v in o.data.vertices:
  q=o.matrix_world@v.co;x=K.x+(q.x-K.x)*.82;z=K.z+(q.z-K.z)*.84
  p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is None:continue
  off=.0014 if 'outer' in o.name else .0020
  v.co=inv@(p+n*off);npts+=1
 o.data.update();stats[o.name]=npts
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v115-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v115.blend'),compress=True)
(R/'forehead-scale-study-v115.json').write_text(json.dumps({'actual_independent_medallion_parts':len(group),'planar_scale':.88,'relative_medallion_displacement_mm':list((D-C)*1000),'actual_wire_points_adjusted':pts,'native_cosmetic_materials_adjusted':nmat,'actual_cheek_inlay_reprojected_vertices':stats,'draft_not_accepted':True},indent=2))
