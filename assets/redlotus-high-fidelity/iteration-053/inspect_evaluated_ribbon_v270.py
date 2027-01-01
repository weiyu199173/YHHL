import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v270.blend'));dg=bpy.context.evaluated_depsgraph_get();out={}
for i in range(6):
 o=bpy.data.objects[f'V67 actual outer crest glossy flowing ridge {i}'];f=bpy.data.objects[f'V67 individual front outer crest fiber family {i}'];ev=o.evaluated_get(dg);m=ev.to_mesh()
 B=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[list(p.vertices)for p in m.polygons]);ev.to_mesh_clear()
 md=[]
 for mod in o.modifiers:md.append({'name':mod.name,'type':mod.type,'thickness':getattr(mod,'thickness',None),'offset':getattr(mod,'offset',None),'levels':getattr(mod,'levels',None),'render_levels':getattr(mod,'render_levels',None),'show_render':mod.show_render})
 sig=[];dist=[]
 for s in f.data.splines:
  for p in s.points:
   x=f.matrix_world@Vector(p.co[:3]);q,n,_,d=B.find_nearest(x)
   if q is None:continue
   if n.dot(q-Vector((0,-.012,.21)))<0:n=-n
   sig.append((x-q).dot(n)*1000);dist.append(d*1000)
 a=np.array(sig);out[o.name]={'modifiers':md,'signed_evaluated_mm_quantiles':np.quantile(a,[0,.1,.5,.9,1]).tolist(),'fraction_below_eval_surface_30um':float((a<-.03).mean()),'fraction_above_eval_surface_30um':float((a>.03).mean()),'native_curve_hide_render':f.hide_render,'native_curve_bevel_radius_um':f.data.bevel_depth*1e6}
print(json.dumps(out,indent=2));(R/'v67-evaluated-clearance-v270.json').write_text(json.dumps(out,indent=2))
