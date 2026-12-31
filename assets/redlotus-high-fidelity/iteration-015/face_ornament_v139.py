import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v138.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];face=bpy.data.collections['01 Face, eyes & forehead ornament']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return T
T=tree(body)
g=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('V27 separate forehead medallion')];assert len(g)==10
C=sum((center(o) for o in g),Vector())/len(g)
# In the source close-up, cyan ornament is visibly oval/slanted and slightly larger than current circular badge.
A=Matrix.Translation(C)@Matrix.Rotation(math.radians(-14),4,'Y')@Matrix.Diagonal((1.14,1,1.27,1))@Matrix.Translation(-C)
for o in g:o.matrix_world=A@o.matrix_world
bpy.context.view_layer.update()
changed=[]
for o in g:
 if not any(k in o.name.lower() for k in ('outer_rim','red_outer_trace','glass_base','fine_bright_arc')):continue
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  m=m.copy();m.name='V139 source-like brighter ornamental '+m.name;o.data.materials[i]=m;b=m.node_tree.nodes['Principled BSDF'];c=b.inputs['Base Color'].default_value
  if 'outer_rim' in o.name:b.inputs['Base Color'].default_value=(.68,.75,.78,1);b.inputs['Roughness'].default_value=.25
  elif 'red_outer_trace' in o.name:b.inputs['Base Color'].default_value=(.48,.020,.045,1);b.inputs['Roughness'].default_value=.26
  elif 'glass_base' in o.name:b.inputs['Base Color'].default_value=(.14,.55,.61,1);b.inputs['Emission Strength'].default_value=.60
  else:b.inputs['Base Color'].default_value=(.62,.90,.95,1)
  changed.append(o.name)
wire=0
for o in s.objects:
 if o.hide_render or o.type!='CURVE' or not o.name.startswith('V69 real'):continue
 inv=o.matrix_world.inverted()
 for sp in o.data.splines:
  if sp.type!='POLY':continue
  for v in sp.points:
   p=o.matrix_world@Vector(v.co[:3]);d=(p-C).length
   if d>.033:continue
   w=max(0,min(1,(.033-d)/.024))**2;q=p+(A@p-p)*w;v.co=(*(inv@q),1);wire+=1
# Wider actual cyan side cheek ornament: transform planar silhouette slightly, reproject every supported
# vertex on newly refined organic face, preserve independent outer and inner visual layers.
cheeks=[o for o in face.objects if not o.hide_render and o.type=='MESH' and o.name.startswith('V53 fitted cheek inlay')];assert len(cheeks)==2
K=sum((center(o) for o in cheeks),Vector())/len(cheeks);stats={}
for o in cheeks:
 inv=o.matrix_world.inverted();npts=0;miss=0
 for v in o.data.vertices:
  q=o.matrix_world@v.co;x=K.x+(q.x-K.x)*1.30+.0011;z=K.z+(q.z-K.z)*1.27
  p,n,k,d=T.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is None:miss+=1;continue
  off=.0015 if 'outer' in o.name else .00215;v.co=inv@(p+n*off);npts+=1
 o.data.update();stats[o.name]={'supported':npts,'unsupported_preserved':miss}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v139-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v139.blend'),compress=True)
(R/'face-ornament-study-v139.json').write_text(json.dumps({'actual_medallion_parts':len(g),'planar_scale_xz':[1.14,1.27],'tilt_deg':-14,'updated_native_material_parts':changed,'actual_lead_points':wire,'cheek_width_height_scale':[1.3,1.27],'cheek_actual_support':stats,'draft_not_accepted':True},indent=2))
