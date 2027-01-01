"""Independent detachable head interface. Keep A00/A01 source and fitted
control meshes unchanged; cut a planar open neck ring on a separate A02 copy.
No torso compatibility or skeleton claim, later rigging stage."""
import bpy,bmesh,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
from collections import Counter,defaultdict
import os
R=Path.cwd();D=R/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(D/'V277-new-head-multiview-fit.blend'))
s=bpy.data.scenes['A01 | constrained multiview fitted head'];bpy.context.window.scene=s
out=bpy.data.scenes.new('A02 | detachable head - planar neck interface study');out.world=s.world
out.render.engine='CYCLES';out.cycles.samples=64;out.cycles.use_denoising=False
out.render.resolution_x=640;out.render.resolution_y=720;out.render.resolution_percentage=100;out.render.image_settings.file_format='PNG';out.render.image_settings.color_mode='RGB';out.view_settings.view_transform='AgX'
head=None
for o in s.objects:
 q=o.copy();q.name='A02 '+o.name
 if o.type in ['MESH','CAMERA']:q.data=o.data.copy()
 out.collection.objects.link(q)
 if o.type=='CAMERA':out.camera=q
 if 'fitted female head' in o.name:head=q
assert head is not None
bpy.context.window.scene=out
bm=bmesh.new();bm.from_mesh(head.data)
z=-.136 # m, above source highest jagged boundary
geometry=list(bm.verts)+list(bm.edges)+list(bm.faces)
bmesh.ops.bisect_plane(bm,geom=geometry,dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
boundary=[e for e in bm.edges if len(e.link_faces)==1]
bd=set(v for e in boundary for v in e.verts)
for v in bd:
 if abs(v.co.z-z)<1e-5:v.co.z=z
bm.verts.index_update();bm.edges.index_update();adj=defaultdict(list)
for e in boundary:
 u,v=e.verts;adj[u.index].append(v.index);adj[v.index].append(u.index)
components=[];remaining=set(adj)
while remaining:
 todo=[remaining.pop()];group=set(todo)
 while todo:
  x=todo.pop()
  for y in adj[x]:
   if y in remaining:remaining.remove(y);group.add(y);todo.append(y)
 components.append(group)
n_bad=sum(len(a)!=2 for a in adj.values());zerr=max(abs(v.co.z-z)for v in bd)
uv_layers=[l.name for l in head.data.uv_layers]
nonmanifold=sum(len(e.link_faces)>2 or len(e.link_faces)==0 for e in bm.edges)
assert len(components)==1 and n_bad==0 and zerr<1e-6 and nonmanifold==0
# Boundary is intentionally open and loops smooth by original modifier.
for f in bm.faces:f.smooth=True
bm.to_mesh(head.data);bm.free();head.data.update()
assert [l.name for l in head.data.uv_layers]==uv_layers
proof={'separate_scene':out.name,'base_and_global_fit_unchanged':True,'cut_plane_m':z,'open_neck_ring_vertices':len(bd),'open_neck_ring_edges':len(boundary),'connected_boundary_loops':len(components),'boundary_degree_error':n_bad,'boundary_planarity_error_m':zerr,'other_nonmanifold_or_wire_edges':nonmanifold,'new_head_base_vertices':len(head.data.vertices),'new_head_polygons':len(head.data.polygons),'UV_layers_preserved':uv_layers,'note':'Open modular attachment interface only; torso fit, ring retopology and rigging are still pending. The original source and complete A01 fit remain editable and uncut.'}
c=out.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.040,-.010)),'neck-interface':((-.52,-.78,-.70),(0,.004,-.072))}
for name,(direction,target)in views.items():
 target=Vector(target);c.location=target+Vector(direction);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
 out.render.filepath=str(D/f'detachable-{name}.png');bpy.ops.render.render(write_still=True)
 print('RENDERED detachable',name,flush=True)
target=Vector(views['front'][1]);c.location=target+Vector(views['front'][0]);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
for s in bpy.data.scenes:s.render.filepath='//render/'
assert not bpy.data.libraries and not bpy.data.texts and not any(i.packed_file for i in bpy.data.images)
bpy.context.preferences.filepaths.save_version=0
p=D/'V277-new-head-detachable-study.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
proof.update({'file_size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scenes':[s.name for s in bpy.data.scenes]})
json.dump(proof,open(D/'neck-interface-audit.json','w'),indent=2);print(json.dumps(proof,indent=2),flush=True)
