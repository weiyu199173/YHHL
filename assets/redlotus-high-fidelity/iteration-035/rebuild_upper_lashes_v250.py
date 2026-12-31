"""Actual native-aperture-rooted individual upper lashes, original mesh and old supplemental curves retained."""
import bpy,json,math,random,statistics as st,bisect
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v249.blend'))
study=json.loads((R/'actual-lid-edge-study-v249.json').read_text())
body=bpy.data.objects['Continuous organic body and flexible suit'];e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();b=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=False)
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];out={}
def hit(x,z):return b.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)[0]
for side,s in [('L',-1),('R',1)]:
 old=bpy.data.objects[side+' thin separate curved upper lashes'];cols=list(old.users_collection)
 a=study[side]['probes'];n=len(a);xmin=abs(a[0]['x']);xmax=abs(a[-1]['x']);rng=random.Random(25000 if s==-1 else 25001)
 def interpolate(x):
  q=abs(x);j=bisect.bisect_left([abs(v['x']) for v in a],q)
  j=min(n-1,max(1,j));a0=a[j-1];a1=a[j];t=(q-abs(a0['x']))/(abs(a1['x'])-abs(a0['x']))
  return (1-t)*a0['upper']+t*a1['upper']
 d=bpy.data.curves.new(f'V250 {side} actual aperture-rooted upper lashes','CURVE');d.dimensions='3D';d.resolution_u=2;d.bevel_depth=.000018;d.bevel_resolution=1
 for mat in old.data.materials:
  cp=mat.copy();cp.name=f'V250 {side} satin lash {len(d.materials)}';p=next(n for n in cp.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.61;d.materials.append(cp)
 roots=[];lengths=[];max_lift=0;rejected=0
 for i in range(76):
  t=.025+.95*(i+rng.uniform(.1,.9))/76;x=s*(xmin+t*(xmax-xmin))
  z=interpolate(x)+.00022+rng.uniform(.000015,.00010);h=hit(x,z)
  if h is None or h.y>=-.078:rejected+=1;continue
  root=Vector((x,h.y-.000018,z));length=.0014+.0031*math.sin(math.pi*t)**.7*(.82+.26*t)*rng.uniform(.75,1.2)
  lateral=s*(.00025+.00085*t)*rng.uniform(.72,1.18);up=length*(.38+.11*t);front=length*.89
  ps=[]
  for j in range(8):
   u=j/7;ps.append(root+Vector((lateral*u**1.30,-front*(u-.15*u*u),up*(.25*u+.75*u*u))))
  sp=d.splines.new('POLY');sp.points.add(7);sp.material_index=rng.randrange(len(d.materials))
  for j,p in enumerate(ps):
   u=j/7;sp.points[j].co=(*p,1);sp.points[j].radius=max(.055,(1-u)**.82*rng.uniform(.80,1.11))
  roots.append(root);lengths.append(sum((b-a).length for a,b in zip(ps,ps[1:])));max_lift=max(max_lift,abs(root.y-h.y))
 assert len(d.splines)>=70 and len(d.splines)<=76
 o=bpy.data.objects.new(d.name,d)
 for c in cols:c.objects.link(o)
 for c in cols:c.objects.unlink(old)
 arch.objects.link(old);old.hide_render=old.hide_viewport=True
 out[side]={'actual_native_lash_mesh_preserved':'Independent lashes','old_supplemental_fibers':len(old.data.splines),'actual_new_fibers':len(d.splines),'rejected_root_samples':rejected,'max_root_skin_lift_m':max_lift,'length_range_m':[min(lengths),max(lengths)],'median_length_m':st.median(lengths),'upper_aperture_contour_samples':n}
e.to_mesh_clear();import runpy;runpy.run_path(str(R/'balance_brow_density_v250.py'),run_name='__main__');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v250.blend'),compress=True)
(R/'upper-lash-groom-study-v250.json').write_text(json.dumps(out,indent=2));print(out)
