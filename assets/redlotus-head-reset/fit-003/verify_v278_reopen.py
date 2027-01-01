"""Actual saved asset re-open. Explicitly update each scene before reading
world coordinates, so inactive-scene transforms never corrupt eye metrics."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
R=Path.cwd();D=R/'fit-003';file=D/'V278-selected-new-anatomy.blend'
bpy.ops.wm.open_mainfile(filepath=str(file))
sc={s.name.split(' | ')[0]:s for s in bpy.data.scenes};assert set(sc)=={'A00','A01','A02','A03','A04'}
prior=json.load(open(R/'fit-002b/editable-reopen-proof.json'))['objects'];a=np.load(D/'contour_hybrid_large_eye-geometry.npz');p=a['source'];q=a['vertices'];scale=float(a['eye_scale'])
def snapshot(s):
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 h=[o for o in s.objects if o.type=='MESH'and ('neutral source head'in o.name or 'fitted female head'in o.name)];assert len(h)==1;h=h[0]
 eye=[o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==546];assert len(eye)==2 and len({o.data.as_pointer()for o in eye})==2
 coords=np.array([v.co[:]for v in h.data.vertices]);world=np.array([(h.matrix_basis@v.co)[:]for v in h.data.vertices])*1000;assert h.parent is None and not h.constraints
 ep={}
 for o in eye:
  assert o.parent is None and not o.constraints;pts=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices])*1000
  center=(pts.max(0)+pts.min(0))/2;side='L'if center[0]>0 else 'R';ep[side]={'pts':pts,'center':center,'vertices':len(pts)}
 return {'obj':h,'coords':coords,'world':world,'eyes':ep,'polys':[tuple(f.vertices)for f in h.data.polygons],'uv':np.array([l.uv[:]for l in h.data.uv_layers[0].data])}
ss={k:snapshot(s)for k,s in sc.items()}
def sha(coords):return hashlib.sha256(np.asarray(coords,dtype='<f4').tobytes()).hexdigest()
assert all(sha(ss[k]['coords'])==prior[k]['coordinates_SHA256']for k in ('A00','A01','A02'))
assert np.max(abs(ss['A01']['coords']-p))<2e-8 and np.max(abs(ss['A03']['coords']-q))<2e-8
assert ss['A01']['polys']==ss['A03']['polys'] and np.array_equal(ss['A01']['uv'],ss['A03']['uv'])
eyeproof=[]
for side in ('L','R'):
 b=ss['A01']['eyes'][side];c=ss['A03']['eyes'][side];u=ss['A04']['eyes'][side];p0=b['pts'];p1=c['pts'];center=b['center'];expected=center+(p0-center)*scale
 err=float(np.max(np.linalg.norm(p1-expected,axis=1)))
 orig=ss['A01']['world']-center;dist=np.linalg.norm(orig,axis=1);k=(dist>10)&(dist<13.2)&(orig[:,1]<.5);delta=np.linalg.norm(ss['A03']['world'][k]-center,axis=1)-scale*dist[k]
 print('EYE',side,'err',err,'A04',np.max(abs(u['pts']-p1)),'centers',center,c['center'],u['center'],flush=True);assert err<.002 and np.max(abs(u['pts']-p1))<.002
 eyeproof.append({'side':side,'source_world_center_mm':center.tolist(),'uniform_scale':scale,'transform_error_max_mm':err,'source_eye_diameter_mm_xyz':(p0.max(0)-p0.min(0)).tolist(),'selected_eye_diameter_mm_xyz':(p1.max(0)-p1.min(0)).tolist(),'contact_count':int(k.sum()),'radial_proxy_p90_abs_mm':float(np.percentile(abs(delta),90)),'radial_proxy_max_outward_mm':float(max(delta))})
h=ss['A04']['obj'];counts=Counter(tuple(sorted(e))for f in h.data.polygons for e in f.edge_keys);edges=[e for e,n in counts.items()if n==1];degree=Counter(i for e in edges for i in e);assert all(n==2 for n in degree.values())and len(edges)==len(degree)==68
adj=defaultdict(list)
for i,j in edges:adj[i].append(j);adj[j].append(i)
seen=set();todo=[next(iter(degree))]
while todo:
 i=todo.pop()
 if i in seen:continue
 seen.add(i);todo.extend(adj[i])
assert seen==set(degree) and all(abs(h.data.vertices[i].co.z+.136)<1e-6 for i in degree)and max(counts.values())==2
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
r={'file':file.name,'size':file.stat().st_size,'SHA256':hashlib.sha256(file.read_bytes()).hexdigest(),'reopen_pass':True,'exact_V277_A00_A01_A02_coordinates':True,'A03_expected_coordinates_exact_float32':True,'A01_A03_topology_UV_exact':True,'source_scene_count':3,'new_scene_count':2,'geometry':{k:{'vertices':len(s['coords']),'polygons':len(s['polys']),'coordinates_SHA256':sha(s['coords']),'eyes':len(s['eyes'])}for k,s in ss.items()},'eye_world_reference_audit':eyeproof,'A04_neck_one_ring_68':True,'no_private_image_no_text_no_external_libraries':True,'rigged':False}
json.dump(r,open(D/'V278-reopen-proof.json','w'),indent=2);print(json.dumps(r,indent=2))
