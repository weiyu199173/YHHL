"""Save a reversible actual posterior-wall repair, preserving source shape keys,
mesh topology, UV, unaffected coordinates and independent eyeball objects."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
R=Path.cwd();D=R/'fit-005'
src=R/'fit-004/V279-dense-sculpt-editable.blend';bpy.ops.wm.open_mainfile(filepath=str(src))
sc={s.name.split(' | ')[0]:s for s in bpy.data.scenes}
def digest(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def co(m):return np.array([v.co[:] for v in m.vertices],np.float32)
def ev(o):
 bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();p=co(m);t=np.array([q.vertices[:]for q in m.loop_triangles],np.int32);e.to_mesh_clear();return p,t
def audit(p,t):
 tri=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p*1000],tri,all_triangles=True)
 pairs=set((i,j)for i,j in b.overlap(b)if i<j and not set(tri[i]).intersection(tri[j]))
 return pairs
def eyes(s):
 out={}
 for o in s.objects:
  if o.type=='MESH'and len(o.data.vertices)==546:
   p=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices],np.float32);c=(p.max(0)+p.min(0))/2
   out['L'if c[0]>0 else'R']=(digest(p),c,p)
 return out
def uv(o):return digest(np.array([u.uv[:]for u in o.data.uv_layers[0].data],np.float32))
def coords_key(k):return np.array([v.co[:]for v in k.data],np.float32)
out={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'method':'harmonic disk with preserved boundary; no topology deletion', 'source_reversible':True,'results':{}}
for label in ['A03','A05']:
 s=sc[label];bpy.context.window.scene=s;bpy.context.view_layer.update();h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)>3000)
 d=np.load(D/(label+'-probe.npz'));pm,t=d['p'],d['t'];q=np.load(D/(label+'-t12.5-d2.5.npy'));mask=np.any(q!=pm,axis=1)
 if label=='A03':
  original=co(h.data);assert not h.data.shape_keys
  basis=h.shape_key_add(name='Basis | V278 original cage',from_mix=False);relative=basis
 else:
  original,t0=ev(h);assert np.array_equal(t,t0)
  relative=h.data.shape_keys.key_blocks[1]
  assert abs(relative.value-1)<1e-8
 assert np.max(abs(original*1000-pm))<2e-5
 target=original.copy();target[mask]=q[mask]/1000
 assert np.all(original[mask,1]>.0125) and np.array_equal(original[~mask],target[~mask])
 old_uv=uv(h);old_eyes=eyes(s)
 old=audit(original,t);new=audit(target,t)
 assert len(new-old)==0
 k=h.shape_key_add(name='V280 posterior orbital wall repair',from_mix=False);k.relative_key=relative;key_target=coords_key(relative);key_target[mask]=target[mask];k.data.foreach_set('co',key_target.ravel());k.value=1
 h.data.update();bpy.context.view_layer.update()
 if label=='A03':raw_eval,raw_t=ev(h);sub=next(a for a in h.modifiers if a.type=='SUBSURF');sub.levels=0;bpy.context.view_layer.update();actual,tt=ev(h);sub.levels=2;sub.render_levels=2;bpy.context.view_layer.update()
 else:actual,tt=ev(h)
 print('actual check',label,'triangulation exact',np.array_equal(tt,t),'error',float(np.max(abs(actual-target))),flush=True)
 assert np.max(abs(actual-target))<1e-7
 actual_pairs=audit(actual,tt)
 assert len(actual_pairs)==len(new)
 assert np.array_equal(actual[~mask],original[~mask])
 assert uv(h)==old_uv and all(v[0]==eyes(s)[j][0] for j,v in old_eyes.items())
 # Conservative distance from any changed triangle to the independent eye
 # via its minimum y (posterior side); eye's max y is actual mesh extent.
 am=(mask[t].any(1));affected=t[am];min_clear={}
 for side,(sha,c,ep) in old_eyes.items():
  faces=affected[(target[affected][:,:,0].mean(1)>0)==(side=='L')]
  min_clear[side]=float((target[faces][:,:,1].min()-ep[:,1].max())*1000)
 assert min(min_clear.values())>0
 res={'vertices':len(original),'polygons':len(h.data.polygons),'triangles':len(t),'UV_SHA256':old_uv,'unchanged_outside_patch_n':int((~mask).sum()),'moved_vertices_n':int(mask.sum()),'max_displacement_mm':float(np.max(np.linalg.norm((target-original)*1000,axis=1))),'min_posterior_eye_clearance_bound_mm':min_clear,'original_coords_SHA256':digest(original),'target_coords_SHA256':digest(target),'actual_coords_SHA256':digest(actual),'source_pairs':len(old),'repaired_pairs':len(actual_pairs),'new_pairs_fixed_source_triangulation':len(new-old),'actual_evaluated_triangulation_exact':bool(np.array_equal(tt,t)),'eye_SHA256':{j:v[0]for j,v in old_eyes.items()},'source_key_and_repair_separable':True}
 if label=='A03':
  sub.levels=2;bpy.context.view_layer.update();p2,t2=ev(h);res['subdiv2_pairs']=len(audit(p2,t2))
  sub.levels=3;bpy.context.view_layer.update();p3,t3=ev(h);res['subdiv3_pairs']=len(audit(p3,t3));sub.levels=2;sub.render_levels=2
  assert res['subdiv2_pairs']==0 and res['subdiv3_pairs']==0
  s.name='A03 | V280 cage - toggle posterior repair'
 else:
  assert len(new)==0
  counts=Counter(tuple(sorted(e)) for f in h.data.polygons for e in f.edge_keys);bd=[e for e,count in counts.items()if count==1];deg=Counter(v for e in bd for v in e)
  assert len(bd)==516 and set(deg.values())=={2}and max(counts.values())==2
  assert np.array_equal(actual[original[:,2]<-.125],original[original[:,2]<-.125])
  res['neck_ring_edges']=len(bd);res['neck_nonmanifold_other']=sum(c>2 for c in counts.values());res['neck_exact']=True
  s.name='A05 | V280 dense - toggle posterior repair'
 out['results'][label]=res;print(label,res,flush=True)
for s in bpy.data.scenes:s.render.filepath='//render/'
bpy.context.window.scene=sc['A05'];assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
bpy.context.preferences.filepaths.save_version=0;f=D/'V280-orbital-wall-repair-editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
out.update(file=f.name,bytes=f.stat().st_size,SHA256=hashlib.sha256(f.read_bytes()).hexdigest())
json.dump(out,open(D/'V280-final-audit.json','w'),indent=2)
