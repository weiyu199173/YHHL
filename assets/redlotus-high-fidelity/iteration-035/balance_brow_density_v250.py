"""V248 actual render showed excessive thinning; restore natural density while preserving new coherent grooming."""
import bpy,json,math,random,statistics as st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
def balance():
 R=Path.cwd();body=bpy.data.objects['Continuous organic body and flexible suit'];e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();b=BVHTree.FromPolygons([body.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=False)
 arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];results={}
 for side in ('L','R'):
  source=bpy.data.objects['V231 independent individual rooted anatomical brow '+side];old=bpy.data.objects['V248 independent surface-rooted natural brow '+side];cols=list(old.users_collection)
  d=bpy.data.curves.new('V250 balanced surface-rooted brow '+side,'CURVE');d.dimensions='3D';d.resolution_u=2;d.bevel_resolution=1;d.bevel_depth=.000037
  for mat in source.data.materials:
   cp=mat.copy();cp.name=f'V250 {side} balanced brow keratin {len(d.materials)}';p=next(n for n in cp.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.53;d.materials.append(cp)
  rng=random.Random(25080 if side=='L' else 25081);bins={}
  for sp in source.data.splines:
   p=sp.points[0].co;bins.setdefault((math.floor(abs(p.x)/.002),math.floor(p.z/.0014)),[]).append(sp)
  chosen=[]
  for key,group in sorted(bins.items()):
   rng.shuffle(group);chosen.extend(group[:max(1,round(len(group)*.86))])
  dz=[];lengths=[];src_dz=[];miss=0
  for sp in chosen:
   src=[Vector(p.co[:3]) for p in sp.points];r=src[0];ps=[]
   for i,p in enumerate(src):
    t=i/(len(src)-1);x=r.x+(p.x-r.x)*.98;z=r.z+(p.z-r.z)*(.66+.08*min(1,abs(r.x)/.06))
    h=b.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)[0]
    if h is None or h.y>=-.07:break
    lift=.000055+.000145*math.sin(math.pi*t)+.000095*t
    ps.append(Vector((x,h.y-lift,z)))
   if len(ps)!=len(src):miss+=1;continue
   ns=d.splines.new('POLY');ns.points.add(len(ps)-1);ns.material_index=sp.material_index
   for i,p in enumerate(ps):
    ns.points[i].co=(*p,1);ns.points[i].radius=max(.065,float(sp.points[i].radius)*(.97-.03*i/(len(ps)-1)))
   dz.append(abs(ps[-1].z-ps[0].z));src_dz.append(abs(src[-1].z-src[0].z));lengths.append(sum((q-p).length for p,q in zip(ps,ps[1:])))
  assert 1250<len(d.splines)<len(source.data.splines)
  o=bpy.data.objects.new(d.name,d)
  for col in cols:col.objects.link(o)
  for col in cols:col.objects.unlink(old)
  arch.objects.link(old);old.hide_render=old.hide_viewport=True
  results[side]={'actual_original_fibers':len(source.data.splines),'actual_over_thinned_v248_fibers':len(old.data.splines),'actual_new_balanced_fibers':len(d.splines),'root_bins':len(bins),'actual_failed_roots':miss,'actual_median_original_vertical_tip_extent_m':st.median(src_dz),'actual_median_new_vertical_tip_extent_m':st.median(dz),'actual_median_length_m':st.median(lengths),'actual_radius_m':d.bevel_depth,'root_surface_lift_m':.000055,'source_and_v248_archived':True}
 e.to_mesh_clear();(R/'balanced-brow-study-v250.json').write_text(json.dumps(results,indent=2));print(results)
if __name__=='__main__':balance()
