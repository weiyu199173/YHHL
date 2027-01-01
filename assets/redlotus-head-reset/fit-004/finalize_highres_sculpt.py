"""Actual independent V279 high-res, clean open neck, preserved A03 cage.
The ONE reversible shape key on new level-3 surface holds direct sculpt
coordinates, not fitted old-face morphs. Basis is exact source on retained
vertices. User can inspect either evaluated state or apply the key.
Actual renders and cut-mesh BVH checks for both states."""
import bpy,bmesh,numpy as np,json,hashlib,gc
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
from pathlib import Path
R=Path.cwd();D=R/'fit-004'
bpy.ops.wm.open_mainfile(filepath=str(D/'V279-dense-source-work.blend'))
base=bpy.data.scenes['A03 | V278 selected anatomical contour'];s=bpy.data.scenes['A05 | V279 dense source surface'];bpy.context.window.scene=s
cage=next(o for o in base.objects if o.type=='MESH'and len(o.data.vertices)==3706);mod=next(x for x in cage.modifiers if x.type=='SUBSURF');mod.levels=mod.render_levels=2
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==235537)
orig=np.array([v.co[:]for v in h.data.vertices],dtype=np.float32)
selected=np.load(D/'soft_balanced-dense-sculpt.npz')['vertices']
assert len(orig)==len(selected)
assert np.array_equal(orig[orig[:,2]<-.125],selected[orig[:,2]<-.125])
# Real clean planar cut on dense source mesh. Interpolated new boundary
# vertices are on unchanged neck region. Retained source coordinates map
# exactly back to original IDs; no sculpt hidden by new topology.
bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table();bm.verts.index_update()
layer=bm.verts.layers.int.new('V279_source_vertex_id')
for v in bm.verts:v[layer]=v.index+1
z=-.136
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bm.verts.index_update();bm.edges.index_update();bd=[e for e in bm.edges if len(e.link_faces)==1];bv={v for e in bd for v in e.verts}
for v in bv:
 if abs(v.co.z-z)<1e-5:v.co.z=z
degree=Counter(v.index for e in bd for v in e.verts);adj=defaultdict(list)
for e in bd:
 a,b=e.verts;adj[a.index].append(b.index);adj[b.index].append(a.index)
seen=set();todo=[next(iter(degree))]
while todo:
 i=todo.pop()
 if i in seen:continue
 seen.add(i);todo.extend(adj[i])
planarity=max(abs(v.co.z-z)for v in bv);nm=sum(len(e.link_faces)>2 or len(e.link_faces)==0 for e in bm.edges)
assert seen==set(degree) and all(n==2 for n in degree.values()) and nm==0 and planarity<1e-6
ring_n=len(bv);edge_n=len(bd)
for f in bm.faces:f.smooth=True
bm.to_mesh(h.data);bm.free();h.data.update();gc.collect()
# UV interpolation preserved through BMesh. ID attribute is only temporary;
# verify retained exact correspondence before constructing real shape key.
att=h.data.attributes.get('V279_source_vertex_id')
P=np.array([v.co[:]for v in h.data.vertices],dtype=np.float32)
if att:
 ids=np.array([v.value-1 for v in att.data],dtype=int)
else:
 ids=np.full(len(P),-1,dtype=int)
good=(ids>=0)&(ids<len(orig));same=np.zeros(len(P),bool)
same[good]=np.all(P[good]==orig[ids[good]],axis=1)
# Fallback exact coordinate correspondence only if asset transfer lost int
# attributes. New cut edge vertices are identifiable by known plane.
if not np.all(same|(abs(P[:,2]-z)<1e-6)):
 index={tuple(row):i for i,row in enumerate(orig)}
 for i in np.flatnonzero(~same & (abs(P[:,2]-z)>=1e-6)):
  j=index.get(tuple(P[i]),-1)
  if j>=0:ids[i]=j;same[i]=True
assert np.all(same|(abs(P[:,2]-z)<1e-6)),int((~same & (abs(P[:,2]-z)>=1e-6)).sum())
Q=P.copy();Q[same]=selected[ids[same]]
assert np.array_equal(P[P[:,2]<-.125],Q[P[:,2]<-.125])
if att:h.data.attributes.remove(att)
h.name='A05 V279 actual level3 sculpt (unpainted)'
h.data.name='V279 dense surface – valid neck interface'
# Shape key 1 is the selected DIRECT high-density sculpt, not the rejected
# previous face. Basis and key share UV and connectivity exactly.
basis=h.shape_key_add(name='Basis – raw V278 level3 clean source',from_mix=False)
sculpt=h.shape_key_add(name='V279 direct anatomical sculpt',from_mix=False)
sculpt.data.foreach_set('co',Q.ravel());sculpt.value=1.;h.data.update()
assert len(h.data.shape_keys.key_blocks)==2 and not h.modifiers
assert len(h.data.uv_layers)>=1
h.data.calc_loop_triangles();tri=[tuple(t.vertices)for t in h.data.loop_triangles]
from mathutils.bvhtree import BVHTree
def overlaps(v):
 b=BVHTree.FromPolygons([Vector(p)for p in v],tri,all_triangles=True,epsilon=0);raw=b.overlap(b);out=set()
 for i,j in raw:
  if i<j:
   a,c=tri[i],tri[j]
   if not(a[0]in c or a[1]in c or a[2]in c):out.add((i,j))
 del raw;gc.collect();return out
o0=overlaps(P);o1=overlaps(Q)
print('CLEAN actual overlap',len(o0),len(o1),'new',len(o1-o0),flush=True)
assert len(o1-o0)==0
uv=np.array([u.uv[:]for u in h.data.uv_layers[0].data],dtype=np.float32)
audit={'source_V278_cage_vertices':len(cage.data.vertices),'source_high_density_uncut_vertices':len(orig),'source_high_density_uncut_triangles':470528,'actual_clean_dense_vertices':len(P),'actual_clean_dense_polygons':len(h.data.polygons),'actual_clean_dense_triangles':len(tri),'actual_clean_uv_loops':len(uv),'uv_layer':h.data.uv_layers[0].name,'UV_SHA256':hashlib.sha256(uv.tobytes()).hexdigest(),'retained_source_vertex_exact_count':int(same.sum()),'new_cut_vertices':int((~same).sum()),'neck_ring_vertices':ring_n,'neck_ring_edges':edge_n,'neck_connected_loops':1,'neck_other_nonmanifold_edges':nm,'neck_planar_error_m':planarity,'neck_sculpt_unchanged':True,'basis_and_single_direct_sculpt_shared_topology_UV':True,'selected':'soft_balanced','selected_alpha':.55,'actual_clean_basis_BVH_nonadjacent_pairs':len(o0),'actual_clean_sculpt_BVH_nonadjacent_pairs':len(o1),'actual_clean_new_pairs':len(o1-o0),'existing_source_internal_overlap_not_fixed':True,'independent_eye_meshes':2,'no_old_face_no_images_no_external_libraries':True,'rigged':False}
# Same neutral studio cameras and same geometry (no material tweaks).
s.name='A05 | V279 dense sculpt – toggle Basis to compare';bpy.context.window.scene=s;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.053,-.010))}
for label,val in [('clean-basis',0.),('clean-sculpt',1.)]:
 sculpt.value=val;bpy.context.view_layer.update()
 for n,(dr,t)in views.items():
  t=Vector(t);c.location=t+Vector(dr);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/(label+'-'+n+'.png'))
  bpy.ops.render.render(write_still=True);print('RENDERED',label,n,flush=True)
# Same near camera as V278 and trial renders.
s.render.resolution_x=800;s.render.resolution_y=900;s.cycles.samples=64;c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36;c.data.dof.use_dof=False
t=Vector((0,-.014,-.040));c.location=t+Vector((-.20,-.59,.015));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
for label,val in [('clean-basis',0.),('clean-sculpt',1.)]:
 sculpt.value=val;bpy.context.view_layer.update();s.render.filepath=str(D/(label+'-105mm.png'));bpy.ops.render.render(write_still=True);print('RENDERED',label,'105mm',flush=True)
# Macro detail with same source geometry and lighting. Camera matches prior
# macro trials exactly; no skin color, lipstick, shadows from fake texture.
s.render.resolution_x=860;s.render.resolution_y=550;s.cycles.samples=64
for group,t,ortho in [('eyes',Vector((0,-.006,.007)),.105),('lips',Vector((0,-.023,-.068)),.064)]:
 c.data.type='ORTHO';c.data.ortho_scale=ortho;c.location=t+Vector((0,-1.25,.018));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
 for label,val in [('clean-basis',0.),('clean-sculpt',1.)]:
  sculpt.value=val;bpy.context.view_layer.update();s.render.filepath=str(D/(label+'-macro-'+group+'.png'));bpy.ops.render.render(write_still=True);print('RENDERED',label,group,flush=True)
# Save actual selected dense head as default, source cage independently
# editable in A03. Original V278 full 5-scene .blend remains immutable.
sculpt.value=1.;c.data.type='ORTHO';c.data.ortho_scale=.277;t=Vector((0,0,-.010));c.location=t+Vector((0,-1.3,0));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=640;s.render.resolution_y=720;s.cycles.samples=64
for sc in bpy.data.scenes:sc.render.filepath='//render/'
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
bpy.context.preferences.filepaths.save_version=0
out=D/'V279-dense-sculpt-editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
audit.update({'file':out.name,'bytes':out.stat().st_size,'SHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'scenes':[x.name for x in bpy.data.scenes],'basis_sha_float32':hashlib.sha256(P.astype('<f4').tobytes()).hexdigest(),'sculpt_sha_float32':hashlib.sha256(Q.astype('<f4').tobytes()).hexdigest()})
json.dump(audit,open(D/'V279-final-dense-audit.json','w'),indent=2);print(json.dumps(audit,indent=2),flush=True)
