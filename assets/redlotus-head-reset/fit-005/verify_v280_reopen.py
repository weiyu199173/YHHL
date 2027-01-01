import bpy,numpy as np,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
R=Path.cwd();D=R/'fit-005';f=D/'V280-orbital-wall-repair-editable.blend';a=json.load(open(D/'V280-final-audit.json'))
assert hashlib.sha256(f.read_bytes()).hexdigest()==a['SHA256'];bpy.ops.wm.open_mainfile(filepath=str(f))
def digest(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def evalmesh(o):
 bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();p=np.array([v.co[:]for v in m.vertices],np.float32);t=np.array([q.vertices[:]for q in m.loop_triangles],np.int32);e.to_mesh_clear();return p,t
def overlaps(p,t):
 tri=t.tolist();tree=BVHTree.FromPolygons([Vector(v)for v in p*1000],tri,all_triangles=True)
 pairs=[(i,j)for i,j in tree.overlap(tree)if i<j and not set(tri[i]).intersection(tri[j])]
 area=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)/2*1e6
 return len(pairs),float(area.min()),int((area<1e-9).sum())
out={}
for label in ('A03','A05'):
 s=next(s for s in bpy.data.scenes if s.name.startswith(label+' |'));bpy.context.window.scene=s
 h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)>3000);k=h.data.shape_keys.key_blocks[-1];assert abs(k.value-1)<1e-8
 if label=='A03':sub=next(m for m in h.modifiers if m.type=='SUBSURF');sub.levels=0
 old_uv=digest([u.uv[:]for u in h.data.uv_layers[0].data]);assert old_uv==a['results'][label]['UV_SHA256']
 k.value=0;p0,t0=evalmesh(h);k.value=1;p1,t1=evalmesh(h)
 assert digest(p0)==a['results'][label]['original_coords_SHA256'] and digest(p1)==a['results'][label]['actual_coords_SHA256']
 c0,amin0,degen0=overlaps(p0,t0);c1,amin1,degen1=overlaps(p1,t1);assert c0==a['results'][label]['source_pairs'] and c1==a['results'][label]['repaired_pairs']
 same=np.all(p0==p1,axis=1);assert same.sum()==a['results'][label]['unchanged_outside_patch_n']
 es={}
 for o in s.objects:
  if o.type=='MESH'and len(o.data.vertices)==546:
   pp=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices],np.float32);side='L'if pp[:,0].mean()>0 else'R';es[side]=digest(pp)
 assert es==a['results'][label]['eye_SHA256']
 res={'reopened_source_and_repaired_exact':True,'source_nonadjacent_BVH_pairs':c0,'repaired_nonadjacent_BVH_pairs':c1,'minimum_triangle_area_mm2_before_after':[amin0,amin1],'degenerate_triangles_before_after':[degen0,degen1],'unchanged_outside_patch':int(same.sum()),'UV_and_eyes_exact':True}
 if label=='A03':
  for level in [2,3]:
   sub.levels=level;pp,tt=evalmesh(h);res[f'subdiv{level}_repair_pairs']=overlaps(pp,tt)[0];assert res[f'subdiv{level}_repair_pairs']==0
  sub.levels=2
 else:
  counts=Counter(tuple(sorted(e))for ff in h.data.polygons for e in ff.edge_keys);bd=[e for e,n in counts.items()if n==1];assert len(bd)==516 and max(counts.values())==2 and np.array_equal(p0[p0[:,2]<-.125],p1[p0[:,2]<-.125])
  np.savez_compressed(D/'V280-reopened-dense-section-arrays.npz',p0=p0*1000,t0=t0,p1=p1*1000,t1=t1);res['neck_exact']=True
 out[label]=res;print(label,res,flush=True)
assert not bpy.data.libraries and not bpy.data.texts and not any(i.packed_file for i in bpy.data.images)
json.dump({'file':f.name,'SHA256':a['SHA256'],'no_private_embeds':True,'reopen_pass':True,'result':out},open(D/'V280-reopen-proof.json','w'),indent=2)
