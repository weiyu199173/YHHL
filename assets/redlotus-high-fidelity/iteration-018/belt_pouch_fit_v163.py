import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v162.blend'));s=bpy.context.scene;belt=s.objects['Complete fitted waist belt'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];col=belt.users_collection[0]
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();T=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);ev.to_mesh_clear();return T
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
BT=tree(belt);G=tree(gar);stats={}
for tag in ['L','R']:
 group=[o for o in s.objects if not o.hide_render and o.name.startswith(tag+' V29 curved independent decorative waist pouch')]
 assert len(group)==11
 base=next(o for o in group if o.name.endswith('base'));C=center(base);p,n,k,d=BT.ray_cast(Vector((C.x,-.7,C.z)),Vector((0,1,0)));assert p is not None
 # Preserve the actual belt interface point and make real source-like rounded compartments more substantial.
 scale=(1.12,1.04,1.18) if tag=='L' else (1.06,1.04,1.16)
 A=Matrix.Translation(p)@Matrix.Rotation(math.radians(-3 if tag=='L' else 4),4,'Y')@Matrix.Diagonal((*scale,1))@Matrix.Translation(-p)
 for o in group:o.matrix_world=A@o.matrix_world
 stats[tag]={'actual_independent_existing_parts':len(group),'actual_belt_anchor':list(p),'relative_scale_xyz':scale}
# Enlarge the previously verified independent rounded clasp modestly around its actual belt anchor.
group=[o for o in s.objects if not o.hide_render and o.name.startswith('V158 independent rounded Bob front waist cosmetic clasp')]
assert len(group)==7
p=Vector((.0376295931637,-.11985784769,-.43152505159));A=Matrix.Translation(p)@Matrix.Diagonal((1.20,1,1.08,1))@Matrix.Translation(-p)
for o in group:o.matrix_world=A@o.matrix_world
# Actual curved flexible lower abdomen cosmetic mounting panel, contiguous from the original abdomen
# carrier to the belt, source-like dark region instead of exposed bright red gap. Independent surface.
m=bpy.data.materials.new('V163 charcoal flexible lower cosmetic belly panel');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.019,.027,.032,1);b.inputs['Roughness'].default_value=.50;b.inputs['Metallic'].default_value=.12
V=[];F=[];rows=29;cols=21
for i in range(rows):
 t=i/(rows-1);z=-.375-.048*t;w=.031*(.80+.20*math.sin(math.pi*t))+.007*t
 for j in range(cols):
  u=2*j/(cols-1)-1;x=.003*math.sin(math.pi*t)+w*u;p,n,k,d=G.ray_cast(Vector((x,-.7,z)),Vector((0,1,0)));assert p is not None
  # Project from front; avoid moving the source case or belt. Narrow fabric panel rests on true suit.
  V.append(p+Vector((0,-.0035,0)))
for i in range(rows-1):
 for j in range(cols-1):
  a=i*cols+j;F.append((a,a+1,a+1+cols,a+cols))
me=bpy.data.meshes.new('V163 true fitted lower abdomen independent dark carrier');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(m)
for f in me.polygons:f.use_smooth=True
sol=o.modifiers.new('flexible inset thickness','SOLIDIFY');sol.thickness=.0009;sol.offset=.0
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v163-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v163.blend'),compress=True)
(R/'belt-pouch-study-v163.json').write_text(json.dumps({'existing_independent_pouch_parts_reposed':stats,'existing_clasp_parts_reposed':len(group),'new_true_supported_flexible_carrier_vertices':len(V),'original_body_and_abdomen_case_unchanged':True,'draft_not_accepted':True},indent=2))
