"""Create reviewable selected V278 anatomy candidate plus separate planar
neck-interface version. All V277 baseline scenes remain independently
selectable and geometry unchanged. Actual Blender renders and audit."""
import bpy,bmesh,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
from pathlib import Path
R=Path.cwd();D=R/'fit-003';label='contour_hybrid_large_eye'
bpy.ops.wm.open_mainfile(filepath=str(R/'fit-002b/V277-new-head-detachable-study.blend'))
base=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=base
h=next(o for o in base.objects if 'fitted female head'in o.name)
arr=np.load(D/(label+'-geometry.npz'));start=arr['source'];verts=arr['vertices'];scale=float(arr['eye_scale'])
assert np.max(abs(np.array([v.co[:]for v in h.data.vertices])-start))<2e-8
def clone_scene(src,name,prefix,mesh_target=None,eye_scale=1.):
 s=bpy.data.scenes.new(name);s.world=src.world;head=None
 for o in src.objects:
  n=o.copy();n.name=prefix+' '+o.name
  if o.type in ('MESH','CAMERA'):n.data=o.data.copy()
  s.collection.objects.link(n)
  if o.type=='CAMERA':s.camera=n
  if o.type=='MESH'and 'fitted female head'in o.name:
   head=n
   if mesh_target is not None:
    assert len(mesh_target)==len(n.data.vertices)
    for v,p in zip(n.data.vertices,mesh_target):v.co=p
    n.data.update()
  if o.type=='MESH'and 'eye.'in o.name and eye_scale!=1:
   a=np.array([v.co[:]for v in n.data.vertices]);c=(a.max(0)+a.min(0))/2
   for v,p in zip(n.data.vertices,c+(a-c)*eye_scale):v.co=p
   n.data.update()
 assert head is not None
 return s,head
A03,head3=clone_scene(base,'A03 | V278 selected anatomical contour','A03 selected',verts,scale)
A04,head4=clone_scene(A03,'A04 | V278 selected detachable head','A04 detachable')
bpy.context.window.scene=A04
# Planar neck ring identical to V277 cut plane, since all lower neck
# vertices are unchanged. Independent copy only; uncut A03 preserved.
bm=bmesh.new();bm.from_mesh(head4.data);z=-.136
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bm.verts.index_update();bm.edges.index_update();boundary=[e for e in bm.edges if len(e.link_faces)==1];bd={v for e in boundary for v in e.verts}
for v in bd:
 if abs(v.co.z-z)<1e-5:v.co.z=z
deg=Counter(v.index for e in boundary for v in e.verts);adj=defaultdict(list)
for e in boundary:
 a,b=e.verts;adj[a.index].append(b.index);adj[b.index].append(a.index)
seen=set();todo=[next(iter(deg))]
while todo:
 a=todo.pop()
 if a in seen:continue
 seen.add(a);todo.extend(adj[a])
planarity=max(abs(v.co.z-z)for v in bd);nm=sum(len(e.link_faces)>2 or len(e.link_faces)==0 for e in bm.edges)
assert set(deg.values())=={2} and seen==set(deg) and nm==0 and planarity<1e-6
ring_n=len(bd);edge_n=len(boundary)
for f in bm.faces:f.smooth=True
bm.to_mesh(head4.data);bm.free();head4.data.update()
v=lambda x:np.array([vv.co[:]for vv in x.data.vertices])
p=lambda x:[tuple(f.vertices)for f in x.data.polygons]
uv=lambda x:np.array([u.uv[:]for u in x.data.uv_layers[0].data])
assert p(h)==p(head3) and np.array_equal(uv(h),uv(head3))
assert np.max(abs(v(h)-start))<2e-8 and np.max(abs(v(head3)-verts))<2e-8
def eval_mesh(s,head):
 bpy.context.window.scene=s;bpy.context.view_layer.update();e=head.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles()
 pts=[x.co.copy()for x in m.vertices];tri=[tuple(t.vertices)for t in m.loop_triangles];e.to_mesh_clear();return pts,tri
def basegeo(h):
 h.data.calc_loop_triangles();return [z.co.copy()for z in h.data.vertices],[tuple(t.vertices)for t in h.data.loop_triangles]
def overlaps(a):
 pts,tri=a;b=BVHTree.FromPolygons(pts,tri,all_triangles=True,epsilon=0)
 return {(i,j)for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j])}
a=basegeo(h);b=basegeo(head3);ao=overlaps(a);bo=overlaps(b);assert a[1]==b[1]
e0=eval_mesh(base,h);e1=eval_mesh(A03,head3);o0=overlaps(e0);o1=overlaps(e1);assert e0[1]==e1[1]
print('ACTUAL OVERLAP',len(ao),len(bo),len(bo-ao),len(o0),len(o1),len(o1-o0),flush=True)
eyes=[]
for o in base.objects:
 if o.type=='MESH'and 'eye.'in o.name:
  ee=next(x for x in A03.objects if x.type=='MESH'and x.name.endswith(o.name))
  p0=np.array([(o.matrix_basis@w.co)[:]for w in o.data.vertices])*1000;p1=np.array([(ee.matrix_basis@w.co)[:]for w in ee.data.vertices])*1000
  c0=(p0.min(0)+p0.max(0))/2;c1=(p1.min(0)+p1.max(0))/2
  expected=c0+(p0-c0)*scale;err=np.max(np.linalg.norm(p1-expected,axis=1))
  orig=start*1000-c0;dist=np.linalg.norm(orig,axis=1);k=(dist>10)&(dist<13.2)&(orig[:,1]<.5)
  d=np.linalg.norm(verts[k]*1000-c0,axis=1)-dist[k]*scale
  eyes.append({'name':o.name,'uniform_scale':scale,'world_center_shift_mm':float(np.linalg.norm(c1-c0)),'max_uniform_transform_error_mm':float(err),'diameter_xyz_mm_before':(p0.max(0)-p0.min(0)).tolist(),'diameter_xyz_mm_after':(p1.max(0)-p1.min(0)).tolist(),'contact_points':int(k.sum()),'radial_abs_p90_mm':float(np.percentile(abs(d),90)),'radial_max_outward_mm':float(max(d))})
 # separate eyeballs preserved, no shift, actual scaled shape
assert all(x['max_uniform_transform_error_mm']<.002 and x['world_center_shift_mm']<.002 for x in eyes)
audit={'selected':label,'source_vertices':len(a[0]),'source_triangles':len(a[1]),'source_polygons':len(h.data.polygons),'evaluated_vertices':len(e0[0]),'evaluated_triangles':len(e0[1]),'UV_exact':True,'connectivity_exact':True,'baseline_geometry_unchanged':True,'base_BVH_pairs_before':len(ao),'base_BVH_pairs_after':len(bo),'base_BVH_new':len(bo-ao),'subdiv_BVH_pairs_before':len(o0),'subdiv_BVH_pairs_after':len(o1),'subdiv_BVH_new':len(o1-o0),'existing_intersections_retained_not_zero_self_intersection':True,'eyes':eyes,'neck_interface':{'vertices':len(head4.data.vertices),'polygons':len(head4.data.polygons),'ring_vertices':ring_n,'ring_edges':edge_n,'connected_loops':1,'other_nonmanifold_edges':nm,'plane_z_m':z,'planarity_error_m':planarity,'neck_below_neg135mm_unchanged':bool(np.array_equal(start[start[:,2]<-.135],verts[start[:,2]<-.135]))},'rigged':False,'private_image_embedded':False}
# Same camera and lighting as V277; clean detachable mesh chosen for review.
s=A04;bpy.context.window.scene=s;s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.053,-.010))}
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
for n,(dr,t)in views.items():
 t=Vector(t);c.location=t+Vector(dr);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/('selected-detachable-'+n+'.png'));bpy.ops.render.render(write_still=True)
 print('RENDERED selected',n,flush=True)
# Match V277 original 105mm camera for facial comparison.
c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36;c.data.dof.use_dof=False
s.render.resolution_x=800;s.render.resolution_y=900;s.cycles.samples=96
t=Vector((0,-.014,-.040));c.location=t+Vector((-.20,-.59,.015));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(D/'V278-face-105mm-neutral.png');bpy.ops.render.render(write_still=True)
print('RENDERED selected 105mm',flush=True)
# restore default frontal opening.
c.data.type='ORTHO';c.data.ortho_scale=.277;t=Vector((0,0,-.010));c.location=t+Vector((0,-1.3,0));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=640;s.render.resolution_y=720;s.cycles.samples=64
# Configure uncut scene for editable neutral viewing.
A03.render.engine='CYCLES';A03.cycles.samples=64;A03.cycles.use_denoising=False;A03.render.resolution_x=640;A03.render.resolution_y=720;A03.render.resolution_percentage=100
for sc in bpy.data.scenes:sc.render.filepath='//render/'
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
p=D/'V278-selected-new-anatomy.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
audit.update({'file':p.name,'bytes':p.stat().st_size,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'scenes':[sc.name for sc in bpy.data.scenes]})
json.dump(audit,open(D/'V278-actual-final-model-audit.json','w'),indent=2);print(json.dumps(audit,indent=2),flush=True)
