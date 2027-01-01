"""Reopen saved deliverable and check actual mesh data, UV, ring and separation."""
import bpy,numpy as np,json,hashlib,os
from collections import Counter,defaultdict
from pathlib import Path
D=Path.cwd()/os.environ.get('FIT_DIR','fit-002b');p=D/'V277-new-head-detachable-study.blend'
bpy.ops.wm.open_mainfile(filepath=str(p))
a=np.load(D/'final-verts-private.npz')
scenes={s.name.split(' | ')[0]:s for s in bpy.data.scenes}
assert set(scenes)=={'A00','A01','A02'}
head={}
for k,s in scenes.items():
 h=[o for o in s.objects if o.type=='MESH'and ('neutral source head'in o.name or 'fitted female head'in o.name)]
 assert len(h)==1;h=h[0]
 eye=[o for o in s.objects if o.type=='MESH'and 'eye.'in o.name]
 assert len(eye)==2 and len({o.data.as_pointer()for o in eye})==2 and all(len(o.data.vertices)==546 for o in eye)
 head[k]=h
v=lambda h:np.array([x.co[:]for x in h.data.vertices])
assert np.max(np.abs(v(head['A00'])-a['source']))<2e-8
assert np.max(np.abs(v(head['A01'])-a['vertices']))<2e-8
p0=[tuple(q.vertices)for q in head['A00'].data.polygons];p1=[tuple(q.vertices)for q in head['A01'].data.polygons];assert p0==p1
uv=lambda h:np.array([u.uv[:]for u in h.data.uv_layers[0].data])
assert np.array_equal(uv(head['A00']),uv(head['A01']))
h=head['A02'];counts=Counter(tuple(sorted(e))for p in h.data.polygons for e in p.edge_keys)
edges=[e for e,n in counts.items()if n==1];degree=Counter(i for e in edges for i in e);assert set(degree.values())=={2};assert len(edges)==len(degree)==68
adj=defaultdict(list)
for i,j in edges:adj[i].append(j);adj[j].append(i)
seen=set();todo=[next(iter(degree))]
while todo:
 i=todo.pop()
 if i in seen:continue
 seen.add(i);todo.extend(adj[i])
assert seen==set(degree);assert all(abs(h.data.vertices[i].co.z+.136)<1e-6 for i in degree);assert max(counts.values())==2
assert not any(i.packed_file for i in bpy.data.images)and not bpy.data.texts and not bpy.data.libraries
def digest(o):
 x=np.array([v.co[:]for v in o.data.vertices],dtype='<f4')
 return hashlib.sha256(x.tobytes()).hexdigest()
out={'file':p.name,'file_size':p.stat().st_size,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'reopen_pass':True,'scene_count':len(scenes),'objects':{k:{'head':h.name,'vertices':len(h.data.vertices),'polygons':len(h.data.polygons),'coordinates_SHA256':digest(h),'UV_layers':[u.name for u in h.data.uv_layers],'independent_eye_meshes':2}for k,h in head.items()},'source_vertices_exact':True,'actual_fitted_vertices_exact_with_float32_write_tolerance':True,'source_fitted_topology_and_UV_exact':True,'A02_boundary_single_closed_edge_loop':True,'A02_boundary_vertices_edges':[len(degree),len(edges)],'private_images':False,'text_datablocks':[],'external_libraries':[],'rigged':False}
json.dump(out,open(D/'editable-reopen-proof.json','w'),indent=2);print(json.dumps(out,indent=2))
