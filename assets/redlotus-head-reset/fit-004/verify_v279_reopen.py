"""Reopen actual dense asset, inspect mode 0/1 evaluated vertex positions,
exact source cage hash, independent eyes, UV, neck and no private embeds."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
R=Path.cwd();D=R/'fit-004';f=D/'V279-dense-sculpt-editable.blend'
a=json.load(open(D/'V279-final-dense-audit.json'));prior=json.load(open(R/'fit-003/V278-reopen-proof.json'))
bpy.ops.wm.open_mainfile(filepath=str(f))
sc={s.name.split(' | ')[0]:s for s in bpy.data.scenes};assert set(sc)=={'A03','A05'}
def digest(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
s=sc['A03'];bpy.context.window.scene=s;bpy.context.view_layer.update()
cage=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)==3706)
c=np.array([v.co[:]for v in cage.data.vertices],dtype=np.float32);assert digest(c)==prior['geometry']['A03']['coordinates_SHA256']
mod=next(m for m in cage.modifiers if m.type=='SUBSURF');assert mod.levels==2 and mod.render_levels==2
def eyes(s):
 d={}
 for o in s.objects:
  if o.type=='MESH'and len(o.data.vertices)==546:
   assert o.parent is None and not o.constraints
   p=np.array([(o.matrix_basis@v.co)[:]for v in o.data.vertices],dtype=np.float32);center=(p.max(0)+p.min(0))/2
   d['L'if center[0]>0 else 'R']={'sha':digest(p),'center':center.tolist(),'n':len(p)}
 assert len(d)==2;return d
cageeyes=eyes(s)
s=sc['A05'];bpy.context.window.scene=s;bpy.context.view_layer.update()
h=next(o for o in s.objects if o.type=='MESH'and len(o.data.vertices)>200000)
assert not h.modifiers and h.data.shape_keys is not None
keys=h.data.shape_keys.key_blocks;assert len(keys)==2 and abs(keys[1].value-1)<1e-8
b=np.array([v.co[:]for v in keys[0].data],dtype=np.float32);q=np.array([v.co[:]for v in keys[1].data],dtype=np.float32)
assert digest(b)==a['basis_sha_float32'] and digest(q)==a['sculpt_sha_float32']
u=np.array([l.uv[:]for l in h.data.uv_layers[0].data],dtype=np.float32);assert digest(u)==a['UV_SHA256']
assert np.array_equal(b[b[:,2]<-.125],q[b[:,2]<-.125])
def ev_coords(value):
 keys[1].value=value;bpy.context.view_layer.update()
 ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh()
 p=np.array([v.co[:]for v in m.vertices],dtype=np.float32);ev.to_mesh_clear();return p
e0=ev_coords(0.);e1=ev_coords(1.)
err0=float(np.max(abs(e0-b)));err1=float(np.max(abs(e1-q)));assert err0<3e-8 and err1<3e-8
assert eyes(s)==cageeyes
# Actual NC interface boundary; no hidden cut holes.
counts=Counter(tuple(sorted(e))for f in h.data.polygons for e in f.edge_keys);bd=[e for e,n in counts.items()if n==1];deg=Counter(v for e in bd for v in e);assert len(set(deg.values()))==1 and set(deg.values())=={2}
adj=defaultdict(list)
for x,y in bd:adj[x].append(y);adj[y].append(x)
seen=set();to=[next(iter(deg))]
while to:
 x=to.pop()
 if x in seen:continue
 seen.add(x);to.extend(adj[x])
assert seen==set(deg)and max(counts.values())==2 and all(abs(h.data.vertices[i].co.z+.136)<1e-6 for i in deg)
assert len(bd)==a['neck_ring_edges'] and len(deg)==a['neck_ring_vertices']
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
proof={'file':f.name,'bytes':f.stat().st_size,'SHA256':hashlib.sha256(f.read_bytes()).hexdigest(),'reopen_pass':True,'A03_control_cage_coordinates_exact':True,'A03_subdiv_restored_level2':True,'A05_direct_shape_key_single_after_Basis':True,'dense_actual_vertex_n':len(b),'same_UV_and_basis_SHA':True,'evaluated_basis_max_absolute_error_m':err0,'evaluated_sculpt_max_absolute_error_m':err1,'independent_eyes_source_and_dense_exact_world_geometry':True,'eye_SHA256':cageeyes,'neck_single_ring_edges':len(bd),'neck_other_nonmanifold':0,'neck_below_neg125mm_exact':True,'no_packed_private_images_text_libraries':True,'rigged':False}
json.dump(proof,open(D/'V279-reopen-proof.json','w'),indent=2);print(json.dumps(proof,indent=2))
