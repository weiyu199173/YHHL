import bpy,json,statistics as st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd()/'recovered-master-v247.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();e=body.evaluated_get(dg);m=e.to_mesh();b=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=False)
def hit(x,z):return b.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)[0]
def q(a):return [round(x,6) for x in [min(a),st.median(a),max(a)]]
for o in [o for o in bpy.data.collections['RED LOTUS • editable character'].all_objects if 'anatomical brow' in o.name or 'wetline' in o.name or 'upper lashes' in o.name]:
 ds=[]; dr=[];dx=[];dz=[];miss=0
 for sp in o.data.splines:
  p=sp.points[0].co; t=sp.points[-1].co; h=hit(p.x,p.z)
  if h is None:miss+=1;continue
  dr.append(p.y-h.y);dx.append(abs(t.x-p.x));dz.append(t.z-p.z)
  for p in sp.points:
   h=hit(p.co.x,p.co.z)
   if h is not None:ds.append(p.co.y-h.y)
 print(o.name,'root offset',q(dr),'point offsets',q(ds),'dx',q(dx),'dz',q(dz),'miss',miss)
 for mat in o.data.materials:
  print(mat.name,[(n.bl_idname,[(i.name,tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if not i.is_linked and i.name in ('Base Color','Roughness','Color','Melanin','IOR')]) for n in mat.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','BSDF_HAIR_PRINCIPLED','BSDF_GLOSSY','BSDF_DIFFUSE')])
e.to_mesh_clear()
