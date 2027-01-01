"""Create actual independent reversible B/C candidate heads, with visible
source iris material (transparent corneal cap) and identical studio renders."""
import bpy,json,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();D=R/'fit-006';bpy.ops.wm.open_mainfile(filepath=str(D/'neutral-source-001/neutral-head-bases-independent-scenes.blend'))
def mat(name,color,rough=.55):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;return m
skin=mat('V281 neutral warm clay',(.46,.27,.19),.52);sclera=mat('V281 ivory sclera',(.7,.67,.59),.38);iris=mat('V281 brown iris anatomical region',(.055,.029,.018),.45);pupil=mat('V281 dark central pupil region',(.004,.004,.003),.41);limbal=mat('V281 dark limbal iris',(.022,.012,.009),.45)
cornea=bpy.data.materials.new('V281 diagnostic transparent corneal cap');cornea.use_nodes=True;n=cornea.node_tree;n.nodes.clear();out=n.nodes.new('ShaderNodeOutputMaterial');tr=n.nodes.new('ShaderNodeBsdfTransparent');gl=n.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.04;gl.inputs['Color'].default_value=(.9,.9,.9,1);mix=n.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.075;n.links.new(tr.outputs[0],mix.inputs[1]);n.links.new(gl.outputs[0],mix.inputs[2]);n.links.new(mix.outputs[0],out.inputs[0])
allscenes=list(bpy.data.scenes);report={}
for s in allscenes:
 if not s.name.startswith(('B_animation','C_sculpt')):
  bpy.data.scenes.remove(s);continue
 bpy.context.window.scene=s;key=s.name[0];h=next(o for o in s.objects if 'neutral head subset'in o.name)
 g=np.load(D/f'{key}-source-geometry.npz');original=g['p'].astype(np.float32);h.data.vertices.foreach_set('co',original.ravel());h.data.update()
 # Geometry candidate is actual full deformation, reversible. Prefer refined
 # trial if it exists; otherwise render the bounded .8 study.
 choice=D/f'{key}-candidate-safe.npz';choice=choice if choice.exists()else D/f'{key}-candidate-0.80.npz'
 q=np.load(choice)['vertices'].astype(np.float32);basis=h.shape_key_add(name='Basis | untouched CC0 independent source');k=h.shape_key_add(name='V281 inference-guided independent fit');k.data.foreach_set('co',q.ravel());k.value=1;h.data.update()
 h.data.materials.clear();h.data.materials.append(skin)
 eyes=[]
 for o in s.objects:
  if '.sclera.'in o.name:
   p=np.array([v.co[:]for v in o.data.vertices]);c=(p.max(0)+p.min(0))/2;o.data.materials.clear();o.data.materials.append(sclera);o.data.materials.append(cornea);ncap=0
   for f in o.data.polygons:
    cc=np.array(f.center[:]);rr=np.linalg.norm((cc-c)[[0,2]])
    f.material_index=1 if cc[1]<c[1]-.0085 and rr<.0074 else 0;ncap+=int(f.material_index==1)
   eyes.append({'name':o.name,'n_vertices':len(p),'corneal_cap_faces':ncap})
  if '.iris.'in o.name:
   p=np.array([v.co[:]for v in o.data.vertices]);c=(p.max(0)+p.min(0))/2;o.data.materials.clear();[o.data.materials.append(m)for m in [iris,pupil,limbal]]
   for f in o.data.polygons:
    rr=np.linalg.norm((np.array(f.center[:])-c)[[0,2]]);f.material_index=1 if rr<.0024 else 2 if rr>.00535 else 0
   eyes.append({'name':o.name,'n_vertices':len(p),'iris_faces':len(o.data.polygons),'central_pupil_faces':sum(f.material_index==1 for f in o.data.polygons)})
 c=s.camera;s.render.resolution_x=680;s.render.resolution_y=760;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.cycles.seed=31
 for val,tag in [(0,'source'),(1,'fitted')]:
  k.value=val;bpy.context.view_layer.update()
  for view,loc in [('front',(0,-1.3,-.017)),('three-quarter',(-.92,-.92,-.017)),('profile',(-1.3,0,-.017))]:
   c.data.type='ORTHO';c.data.ortho_scale=.25;c.location=loc;c.rotation_euler=(Vector((0,0,-.017))-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'V281-{key}-{tag}-{view}.png');bpy.ops.render.render(write_still=True)
  if val==1:
   c.data.type='PERSP';c.data.lens=105;c.data.sensor_width=36;t=Vector((0,-.014,-.040));c.location=t+Vector((-.20,-.59,.015));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/f'V281-{key}-fitted-105mm.png');bpy.ops.render.render(write_still=True)
 k.value=1;c.data.type='ORTHO';c.data.ortho_scale=.25;c.location=(0,-1.3,-.017);c.rotation_euler=(Vector((0,0,-.017))-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath='//render/';s.name=f'{key} | V281 separate independent inferred fit'
 report[key]={'source_file':choice.name,'vertices':len(q),'faces':len(h.data.polygons),'moved_max_mm':float(np.linalg.norm(q-original,axis=1).max()*1000),'source_sha':hashlib.sha256(original.tobytes()).hexdigest(),'fit_sha':hashlib.sha256(q.tobytes()).hexdigest(),'UV_sha':hashlib.sha256(np.array([u.uv[:]for u in h.data.uv_layers[0].data],np.float32).tobytes()).hexdigest(),'eyes':eyes,'reversible':True}
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('B |'));bpy.data.orphans_purge(do_recursive=True)
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
bpy.context.preferences.filepaths.save_version=0;f=D/'V281-independent-BC-fit-editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
json.dump({'file':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'candidates':report},open(D/'V281-native-proof.json','w'),indent=2)
