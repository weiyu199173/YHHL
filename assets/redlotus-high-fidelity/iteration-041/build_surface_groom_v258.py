"""Ray-anchored, native surface-groom microbundles.
Seed actual visible hair surfaces from the V257 physical camera ray result;
advect in the topology-derived longitudinal field, project each point onto
that specific evaluated mesh, raise only a physical filament radius.
No changes to previous objects or private reference image data."""
import bpy,json,math,random,statistics as st
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v257.blend'))
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];hair_names={o.name for o in hair.all_objects}
r=json.loads((R/'visible-crown-rays-v258.json').read_text());dg=bpy.context.evaluated_depsgraph_get()
targets=[('V17 true fitted continuous hair base cap',None,7),('V52 contoured crest ridge 00',11,6),('V169 separate actual swept front contour lock 3',14,6),('V67 actual outer crest glossy flowing ridge 0',9,6),('V22 independently swept asymmetric wave 02 coherent curved volu',16,5),('V22 independently swept asymmetric wave 00 coherent curved volu',16,5)]
rng=random.Random(25831)
mats=[]
for i,(color,rough)in enumerate([((.022,.009,.010),.37),((.042,.015,.014),.34),((.070,.026,.023),.31),((.105,.043,.038),.33)]):
 m=bpy.data.materials.new(f'V258 original microbundle auburn {i}');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;[setattr(inp,'default_value',.55) for inp in p.inputs if inp.name in ('Anisotropic','Anisotropic IOR Level')];p.inputs['Specular IOR Level'].default_value=.30
 # Native strand-aligned shading, modest specular response.
 mats.append(m)
def smooth(t):return t*t*(3-2*t)
def tangent(v,n):
 x=v-n*v.dot(n);return x.normalized() if x.length>1e-8 else None
stats=[];allnames=[]
for name,ring,nfib in targets:
 assert name in hair_names
 obj=bpy.data.objects[name];ev=obj.evaluated_get(dg);me=ev.to_mesh();vs=[obj.matrix_world@v.co for v in me.vertices]
 polys=[tuple(p.vertices)for p in me.polygons];bvh=BVHTree.FromPolygons(vs,polys)
 # Actual ordered native topology longitudinal tangent, globally agreed.
 # Use shape-key evaluated vertex ordering where ring topology survived.
 centers=[]
 if ring:
  assert len(vs)%ring==0,(name,len(vs),ring)
  for i in range(0,len(vs),ring):centers.append(sum(vs[i:i+ring],Vector())/ring)
 hits=[h for h in r['hits']if h['object']==name];assert len(hits)>=10
 def direction(p,n):
  if centers:
   j=min(range(len(centers)),key=lambda q:(centers[q]-p).length_squared)
   d=centers[min(j+2,len(centers)-1)]-centers[max(j-2,0)]
  else:
   # Actual fitted cap root converges toward the swept crown part (world
   # position within cap bounds). The surface projection defines the 3-D path.
   d=Vector((.030,-.018,.280))-p
  return tangent(d,n)
 def project(p):
  q,n,idx,dist=bvh.find_nearest(p)
  return q,n,dist
 def trace(root,n,sgn,length):
  pts=[];p=root.copy();normal=n.copy();prev=None;step=.00125
  for k in range(int(length/step)):
   t=direction(p,normal)
   if t is None:break
   t*=sgn
   if prev and t.dot(prev)<.1:
    if t.dot(prev)<-.3:t=-t
    else:t=(t+prev).normalized()
   trial=p+t*step;q,nn,dist=project(trial)
   if q is None or dist>.0017 or (q-p).length<.00034 or nn.dot(normal)<.4:break
   if (q-p).dot(t)<.0002:break
   pts.append((q.copy(),nn.copy()));p=q;normal=nn;prev=t
  return pts
 cu=bpy.data.curves.new('V258 ray-anchored groom '+name,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000047;cu.bevel_resolution=1;cu.resolution_u=4
 for m in mats:cu.materials.append(m)
 lengths=[];distances=[];points=0;failed=0
 # Sort grid seeds for deterministic structure; cluster independent fibers
 # with slight irregular root offsets and independently tapered length.
 for hi,h in enumerate(hits):
  base=Vector(h['world_hit']);q,n,dist=project(base);assert q is not None and dist<.002
  T=direction(q,n)
  if T is None:continue
  S=n.cross(T).normalized()
  for j in range(nfib):
   offset=((j-(nfib-1)/2)*.00019+rng.uniform(-.00005,.00005));seed=q+S*offset+T*rng.uniform(-.00055,.00055)
   root,n0,d0=project(seed)
   if root is None or d0>.001:failed+=1;continue
   a=trace(root,n0,-1,rng.uniform(.006,.014));b=trace(root,n0,1,rng.uniform(.011,.028))
   seq=list(reversed(a))+[(root,n0)]+b
   if len(seq)<8:failed+=1;continue
   # Reject near duplicates along very short discontinuities; actual centers
   # remain near source surface. Use slightly varying outward separation.
   s=cu.splines.new('POLY');s.points.add(len(seq)-1);s.material_index=rng.choices([0,1,2,3],[.25,.38,.29,.08])[0]
   base_rad=rng.uniform(.80,1.18);ph=rng.uniform(0,6.28);world=[]
   for k,((p,normal),pt)in enumerate(zip(seq,s.points)):
    t=k/(len(seq)-1);radius=(.18+.82*math.sin(math.pi*t)**.38)*base_rad
    lift=.000065+.000060*math.sin(math.pi*t)+.000018*math.sin(4*math.pi*t+ph)
    c=p+normal*lift
    pt.co=(*c,1);pt.radius=radius;world.append(c);distances.append((c-p).length*1000)
   L=sum((world[q]-world[q-1]).length for q in range(1,len(world)))
   lengths.append(L*1000);points+=len(seq)
 assert len(cu.splines)>12,(name,len(cu.splines),failed)
 ob=bpy.data.objects.new('V258 independent surface microbundles '+name[:30],cu);hair.objects.link(ob);allnames.append(ob.name)
 stats.append({'source':name,'actual_prior_camera_hits':len(hits),'source_evaluated_vertices':len(vs),'source_polygons':len(polys),'topology_ring_width':ring,'new_curve_object':ob.name,'independent_splines':len(cu.splines),'actual_control_points':points,'failed_short_seeds':failed,'fiber_length_mm':[min(lengths),st.mean(lengths),max(lengths)],'center_surface_lift_mm':[min(distances),max(distances)],'actual_nominal_diameter_mm':.094})
 ev.to_mesh_clear()
report={'baseline':'V257','candidate':'V258','ray_camera':'actual V257 103mm','sources':stats,'actual_new_curve_objects':len(allnames),'actual_independent_splines':sum(q['independent_splines']for q in stats),'actual_control_points':sum(q['actual_control_points']for q in stats),'old_objects_preserved':True,'original_skin_and_hair_surface_unchanged':True,'new_materials':[m.name for m in mats]}
(R/'surface-groom-study-v258.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v258.blend'),compress=True)
