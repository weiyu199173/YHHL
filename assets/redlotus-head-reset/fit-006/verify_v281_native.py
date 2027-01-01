import bpy,numpy as np,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path.cwd()/'fit-006';f=D/'V281-independent-BC-fit-editable.blend';a=json.load(open(D/'V281-native-proof.json'));assert hashlib.sha256(f.read_bytes()).hexdigest()==a['sha256'];bpy.ops.wm.open_mainfile(filepath=str(f))
def sha(p):return hashlib.sha256(np.asarray(p,np.float32).tobytes()).hexdigest()
def audit(p,t):
 tt=t.tolist();b=BVHTree.FromPolygons([Vector(q)for q in p*1000],tt,all_triangles=True);return set((i,j)for i,j in b.overlap(b)if i<j and not set(tt[i]).intersection(tt[j]))
def ev(o):
 bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();p=np.array([v.co[:]for v in m.vertices],np.float32);m.calc_loop_triangles();t=np.array([q.vertices[:]for q in m.loop_triangles],np.int32);e.to_mesh_clear();return p,t
out={}
for s in bpy.data.scenes:
 key=s.name[0];bpy.context.window.scene=s;h=next(o for o in s.objects if 'neutral head subset'in o.name);k=h.data.shape_keys.key_blocks;assert len(k)==2 and k[1].value==1
 p=np.array([v.co[:]for v in k[0].data],np.float32);q=np.array([v.co[:]for v in k[1].data],np.float32)
 assert sha(p)==a['candidates'][key]['source_sha'] and sha(q)==a['candidates'][key]['fit_sha']
 assert sha([u.uv[:]for u in h.data.uv_layers[0].data])==a['candidates'][key]['UV_sha']
 sub=next(m for m in h.modifiers if m.type=='SUBSURF')
 res={}
 for lev in [0,2]:
  sub.levels=lev;k[1].value=0;pp,t=ev(h);p0=audit(pp,t);k[1].value=1;qq,t1=ev(h);p1=audit(qq,t1);res[str(lev)]={'source_pairs':len(p0),'fit_pairs':len(p1),'new_pairs':len(p1-p0),'same_triangulation':bool(np.array_equal(t,t1))}
  assert len(p1-p0)==0
  if lev==0:assert np.max(abs(pp-p))<1e-7 and np.max(abs(qq-q))<1e-7
 assert not bpy.data.libraries and not bpy.data.texts and not any(i.packed_file for i in bpy.data.images)
 out[key]=dict(reopened_exact_source_and_key=True,uv_exact=True,actual_audit=res,eye_components=len([o for o in s.objects if '.sclera.'in o.name or '.iris.'in o.name]))
 print(key,out[key],flush=True)
json.dump({'file':f.name,'sha256':a['sha256'],'reopened':True,'no_private_embeds':True,'results':out},open(D/'V281-reopen-proof.json','w'),indent=2)
