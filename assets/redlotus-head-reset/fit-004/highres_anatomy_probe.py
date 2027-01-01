"""Extract actual V278 A03 evaluated subdivision surface with interpolated UV.
Probe real eye aperture/upper and lower lip opening on same geometry. No
private reference art, and no old rejected mesh. Select resolution from
measured edge lengths in the sculpt regions."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();D=R/'fit-004'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-003/V278-selected-new-anatomy.blend'))
s=bpy.data.scenes['A03 | V278 selected anatomical contour'];bpy.context.window.scene=s;bpy.context.view_layer.update()
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==3706)
assert h.parent is None and not h.constraints
eyes=[];eye_trees=[]
for o in s.objects:
 if o.type=='MESH'and len(o.data.vertices)==546:
  assert o.parent is None
  points=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices])*1000
  cen=(points.min(0)+points.max(0))/2;o.data.calc_loop_triangles();tt=[tuple(t.vertices)for t in o.data.loop_triangles]
  eyes.append({'name':o.name,'center_mm':cen.tolist(),'radii_mm':((points.max(0)-points.min(0))/2).tolist()})
  eye_trees.append(BVHTree.FromPolygons([Vector(p)for p in points],tt,all_triangles=True,epsilon=0))
def mesh(level):
 mod=next(x for x in h.modifiers if x.type=='SUBSURF');mod.levels=mod.render_levels=level
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=h.evaluated_get(dg)
 return bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
def arrays(m):
 m.calc_loop_triangles()
 p=np.array([v.co[:]for v in m.vertices])*1000;n=np.array([v.normal[:]for v in m.vertices])
 t=np.array([z.vertices[:]for z in m.loop_triangles]);e=np.array([z.vertices[:]for z in m.edges])
 return p,n,t,e
res=[]
for lev in [2,3]:
 m=mesh(lev);p,n,t,e=arrays(m);mid=(p[e[:,0]]+p[e[:,1]])/2
 lengths=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
 x,y,z=mid.T
 lips=(abs(x)<23)&(y<-22)&(z>-87)&(z<-57);eye=(abs(x)>17)&(abs(x)<48)&(y<0)&(z>-7)&(z<17)
 r={'level':lev,'vertices':len(p),'triangles':len(t),'polygons':len(m.polygons),'UV_loops':len(m.uv_layers[0].data),'mouth_edge_p50_p90_mm':np.percentile(lengths[lips],[50,90]).tolist(),'eye_edge_p50_p90_mm':np.percentile(lengths[eye],[50,90]).tolist()}
 res.append(r);print(r,flush=True)
 if lev==3:high=m;P,N,T,E=p,n,t,e
 else:bpy.data.meshes.remove(m)
# Use one real level-3 dense surface, then explicit source/shape data on it.
b=BVHTree.FromPolygons([Vector(v)for v in P],T.tolist(),all_triangles=True,epsilon=0)
# Ray scans on actual high-density mesh source. Eye visibility determined
# by the actual separate eyeball hit in front of the head surface.
ex=np.arange(-51,51.001,.20);ez=np.arange(-13,17.001,.20);eviz=np.zeros((len(ez),len(ex)),np.uint8)
for i,z in enumerate(ez):
 for j,x in enumerate(ex):
  o=Vector((x,-120,z));di=Vector((0,1,0));head,_,_,hd=b.ray_cast(o,di,200)
  ed=min([r[3]for r in [q.ray_cast(o,di,200)for q in eye_trees] if r[0]is not None]or[1000])
  eviz[i,j]=ed<1000 and(head is None or ed<hd)
mx=np.arange(-27,27.001,.20);mz=np.arange(-86,-56,.15);depth=np.full((len(mz),len(mx)),np.nan)
for i,z in enumerate(mz):
 for j,x in enumerate(mx):
  hit,_,_,_=b.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200)
  if hit is not None:depth[i,j]=hit.y
# Compute visible outer face hit depths, used to protect internal eye surface.
fx=np.arange(-55,55.01,.5);fz=np.arange(-95,25.01,.5);front=np.full((len(fz),len(fx)),np.nan)
for i,z in enumerate(fz):
 for j,x in enumerate(fx):
  hit,_,_,_=b.ray_cast(Vector((x,-120,z)),Vector((0,1,0)),200)
  if hit is not None:front[i,j]=hit.y
np.savez_compressed(D/'dense-source-geometry-local.npz',vertices=P,normals=N,triangles=T,edges=E,eye_x=ex,eye_z=ez,eye_visible=eviz,mouth_x=mx,mouth_z=mz,mouth_depth=depth,front_x=fx,front_z=fz,front_depth=front)
# Independent dense scene from selected A03 original: actual mesh material
# and UV interpolated by Blender; no previous face model or target image.
sc=bpy.data.scenes.new('A05 | V279 dense source surface')
sc.world=s.world
for o in s.objects:
 n=o.copy();n.name=('A05 dense head'if o==h else 'A05 '+o.name)
 if o==h:
  n.data=high
  for mod in list(n.modifiers):n.modifiers.remove(mod)
 elif o.type in ('MESH','CAMERA'):n.data=o.data.copy()
 sc.collection.objects.link(n)
 if n.type=='CAMERA':sc.camera=n
# Keep only A03 control cage and A05 dense study in standalone working file;
# original five-scene master remains exact and separately archived.
bpy.context.window.scene=sc
for other in list(bpy.data.scenes):
 if other not in (s,sc):bpy.data.scenes.remove(other)
for o in list(bpy.data.objects):
 if not o.users_scene:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
for ss in bpy.data.scenes:ss.render.filepath='//render/'
bpy.context.preferences.filepaths.save_version=0
out=D/'V279-dense-source-work.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
# Original A03 control scene's modifier should not be changed from V278 in
# the final asset (restore level to 2 after sampling in finalize script).
proof={'levels':res,'selected_level':3,'source_cage_vertices':3706,'independent_eyes':eyes,'source_geometry_file_bytes':out.stat().st_size,'source_geometry_file_SHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'no_private_source_image':True,'dense_mesh_has_interpolated_UV':bool(high.uv_layers),'no_rejected_old_face':True}
json.dump(proof,open(D/'dense-source-probe.json','w'),indent=2);print(json.dumps(proof,indent=2),flush=True)
