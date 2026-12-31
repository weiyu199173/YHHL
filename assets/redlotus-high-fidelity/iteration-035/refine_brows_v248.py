"""Rebuild editable brow fibers from actual native rooted geometry, not a projected image."""
import bpy,json,math,random,statistics as st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v247.blend'))
body=bpy.data.objects['Continuous organic body and flexible suit'];eo=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=eo.to_mesh()
bvh=BVHTree.FromPolygons([body.matrix_world@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],all_triangles=False)
def surf(x,z):
 h=bvh.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)[0]
 return h.y if h is not None and h.y<-.07 else None
arch=bpy.data.collections['Previous studies • omitted from render (recoverable)'];results={}
for side in ('L','R'):
 old=bpy.data.objects['V231 independent individual rooted anatomical brow '+side]
 cols=list(old.users_collection);c=bpy.data.curves.new('V248 independently groomed brow '+side,'CURVE');c.dimensions='3D';c.resolution_u=2;c.bevel_resolution=1;c.bevel_depth=.0000295
 for n,mat in enumerate(old.data.materials):
  new=mat.copy();new.name=f'V248 satin warm keratin {side} {n}';p=next(n for n in new.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  rgb=tuple(p.inputs['Base Color'].default_value);p.inputs['Base Color'].default_value=(rgb[0]*1.23,rgb[1]*1.18,rgb[2]*1.12,1)
  p.inputs['Roughness'].default_value=.57;c.materials.append(new)
 rng=random.Random(24805+(0 if side=='L' else 1));all_splines=list(old.data.splines);roots=[];old_dz=[];new_dz=[];old_len=[];new_len=[];offsets=[];root_errors=[];miss=0
 # Deterministic stratified density via actual 2mm root bins; keep a coherent coverage across the full brow, not cleared patches.
 bins={}
 for sp in all_splines:
  p=sp.points[0].co;bins.setdefault((math.floor(abs(p.x)/.002),math.floor(p.z/.0014)),[]).append(sp)
 chosen=[]
 for key,group in sorted(bins.items()):
  rng.shuffle(group);n=max(1,round(len(group)*.65));chosen.extend(group[:n])
 for sp in chosen:
  p0=Vector(sp.points[0].co[:3]);ps=[];radii=[];valid=True
  foot=surf(p0.x,p0.z)
  if foot is None:miss+=1;continue
  src=[Vector(p.co[:3]) for p in sp.points]
  # Actual source fibers keep the same roots; groom tips more horizontally, and follow evaluated forehead.
  for i,pt in enumerate(src):
   t=i/(len(src)-1);dx=(pt.x-p0.x)*(.92+0.05*math.sin(abs(p0.x)*87));dz=(pt.z-p0.z)*(.48+.14*min(1,abs(p0.x-.0)/.065))
   x=p0.x+dx;z=p0.z+dz;y=surf(x,z)
   if y is None:valid=False;break
   lift=.000020+.000125*math.sin(math.pi*t)+.00008*t
   ps.append(Vector((x,y-lift,z)));radii.append(max(.07,float(sp.points[i].radius)*(.92-.09*t)))
   offsets.append(lift)
  if not valid:miss+=1;continue
  ns=c.splines.new('POLY');ns.points.add(len(ps)-1);ns.material_index=sp.material_index
  for u,p,rad in zip(ns.points,ps,radii):u.co=(*p,1);u.radius=rad
  roots.append(p0);root_errors.append(math.hypot(ps[0].x-p0.x,ps[0].z-p0.z));old_dz.append(abs(src[-1].z-src[0].z));new_dz.append(abs(ps[-1].z-ps[0].z))
  old_len.append(sum((b-a).length for a,b in zip(src,src[1:])));new_len.append(sum((b-a).length for a,b in zip(ps,ps[1:])))
 obj=bpy.data.objects.new('V248 independent surface-rooted natural brow '+side,c)
 for col in cols:col.objects.link(obj)
 for col in cols:col.objects.unlink(old)
 arch.objects.link(old);old.hide_render=True;old.hide_viewport=True
 assert len(c.splines)>900 and len(c.splines)<len(all_splines)
 results[side]={'old_fibers':len(all_splines),'actual_new_fibers':len(c.splines),'actual_stratified_root_bins':len(bins),'actual_roots_failed_surface':miss,'max_root_xz_error_m':max(root_errors),'median_vertical_tip_extent_old_m':st.median(old_dz),'median_vertical_tip_extent_new_m':st.median(new_dz),'median_old_length_m':st.median(old_len),'median_new_length_m':st.median(new_len),'surface_lift_range_m':[min(offsets),max(offsets)],'old_bevel_radius_m':old.data.bevel_depth,'new_bevel_radius_m':c.bevel_depth,'archived_original':old.name}
eo.to_mesh_clear();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v248.blend'),compress=True)
(R/'natural-brow-study-v248.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
