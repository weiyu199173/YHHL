"""Rebuild independent upper/lower eyelid edge curves at actual evaluated facial aperture."""
import bpy,math,json,statistics as st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v248.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();b=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],all_triangles=False)
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hit(x,z):return b.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)[0]
def deep(x,z):
 h=hit(x,z);return h is None or h.y>-.078
def edges(x):
 # Sample contiguous real body opening and bisect the two transitions using the same BVH.
 zs=[.154+i*.0001 for i in range(181)];groups=[];g=[]
 for z in zs:
  if deep(x,z):g.append(z)
  elif g:groups.append(g);g=[]
 if g:groups.append(g)
 if not groups:return
 q=max(groups,key=len)
 if len(q)<13:return
 lo=q[0];hi=q[-1]
 a=lo-.0001;c=lo
 for _ in range(10):
  mid=(a+c)/2
  if deep(x,mid):c=mid
  else:a=mid
 lo=(a+c)/2;a=hi;c=hi+.0001
 for _ in range(10):
  mid=(a+c)/2
  if deep(x,mid):a=mid
  else:c=mid
 hi=(a+c)/2
 return lo,hi
def mat(name,color,rough,coat):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['IOR'].default_value=1.36
 p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.16
 return m
lower=mat('V249 restrained lower mucosal edge',(.245,.094,.082),.31,.10)
upper=mat('V249 soft upper lash margin',(.102,.038,.033),.45,.035)
meniscus=mat('V249 thin tear meniscus dark rose',(.22,.105,.091),.20,.24)
results={}
def mkcurve(name,cols,pts,bevel,material):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=2;d.bevel_depth=bevel;d.bevel_resolution=2;d.materials.append(material);sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for idx,(p,rad) in enumerate(pts):sp.points[idx].co=(*p,1);sp.points[idx].radius=rad
 o=bpy.data.objects.new(name,d)
 for c in cols:c.objects.link(o)
 return o
for side,s in [('L',-1),('R',1)]:
 old=bpy.data.objects[side+' tiny lower eyelid wetline'];cols=list(old.users_collection)
 oldpts=[Vector(p.co[:3]) for p in old.data.splines[0].points]
 probes=[]
 for i in range(121):
  x=s*(.019+i*.000225);ed=edges(x)
  if ed:
   lo,hi=ed;lower_z=lo-.00012;up_z=hi+.00012
   lower_h=hit(x,lower_z);upper_h=hit(x,up_z)
   if lower_h is not None and upper_h is not None and lower_h.y<-.078 and upper_h.y<-.078:
    probes.append({'x':x,'lower':lo,'upper':hi,'lower_skin_y':lower_h.y,'upper_skin_y':upper_h.y})
 assert len(probes)>70
 p_lower=[];p_upper=[];p_men=[];offset=[]
 for i,q in enumerate(probes):
  t=i/(len(probes)-1);rad=.12+.88*math.sin(math.pi*t)**.55;x=q['x']
  z=q['lower']-.00012;y=q['lower_skin_y']-.000035;p_lower.append((Vector((x,y,z)),rad));offset.append(q['lower']-z)
  z=q['upper']+.00012;y=q['upper_skin_y']-.000035;p_upper.append((Vector((x,y,z)),rad))
  # Separate narrower glistening line on the lower skin side, not an opaque object covering the iris.
  z=q['lower']-.00026;h=hit(x,z)
  if h is not None and h.y<-.078:p_men.append((Vector((x,h.y-.000075,z)),rad*.76))
 mkcurve(f'V249 {side} actual lower mucosal edge',cols,p_lower,.000085,lower)
 mkcurve(f'V249 {side} actual upper lid margin',cols,p_upper,.000072,upper)
 mkcurve(f'V249 {side} separate tear film meniscus',cols,p_men,.000043,meniscus)
 for c in cols:c.objects.unlink(old)
 arch.objects.link(old);old.hide_render=old.hide_viewport=True
 dif=[]
 for p,rad in p_lower:
  nearest=min(oldpts,key=lambda v:abs(v.x-p.x))
  if abs(nearest.x-p.x)<.00055:dif.append((p.z-nearest.z))
 results[side]={'actual_aperture_samples':len(probes),'delete_no_original':True,'lower_curve_points':len(p_lower),'upper_curve_points':len(p_upper),'meniscus_curve_points':len(p_men),'median_actual_old_to_new_lower_z_shift_m':st.median(dif),'max_actual_aperture_offset_m':max(offset),'actual_skin_surface_lift_m':.000035,'edge_radius_m':[.000085,.000072,.000043],'probes':probes}
e.to_mesh_clear();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v249.blend'),compress=True)
(R/'actual-lid-edge-study-v249.json').write_text(json.dumps(results,indent=2));print({s:{k:v for k,v in d.items() if k!='probes'} for s,d in results.items()})
