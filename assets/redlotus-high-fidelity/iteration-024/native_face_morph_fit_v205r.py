import bpy,json,hashlib,math
import numpy as np
from pathlib import Path
from mathutils import Vector,kdtree
R=Path.cwd();D=R/'mh-native-morphs'
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v204.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
# Use the actual official MakeHuman/MPFB native CC0 anatomical targets, not geometric guesses.
# Exact topology and UV correspondence is tested before applying any delta, preserving
# all existing body, hard parts and hair. Store independent editable morph keys.
base=[];uv=[];polys=[];group=''
for l in (D/'base.obj').read_text().splitlines():
 a=l.split()
 if not a:continue
 if a[0]=='v':base.append([float(x) for x in a[1:4]])
 elif a[0]=='vt':uv.append(tuple(float(x) for x in a[1:3]))
 elif a[0]=='g':group=' '.join(a[1:])
 elif a[0]=='f' and group=='body':
  it=[x.split('/') for x in a[1:]];polys.append(([int(x[0])-1 for x in it],[int(x[1])-1 if len(x)>1 and x[1] else -1 for x in it]))
base=np.array(base);ids=sorted({i for f,u in polys for i in f});idx={i:j for j,i in enumerate(ids)}
assert len(ids)==len(body.data.vertices)==13380 and len(polys)==len(body.data.polygons)
topology=sum(list(p.vertices)==[idx[j] for j in f] for p,(f,u) in zip(body.data.polygons,polys))
assert topology==len(polys),(topology,len(polys))
U=body.data.uv_layers['NativeUV'];max_uv=0;uv_checked=0
for p,(f,u) in zip(body.data.polygons,polys):
 for loop,j in zip(p.loop_indices,u):
  if j>=0:max_uv=max(max_uv,(Vector(U.data[loop].uv)-Vector(uv[j])).length);uv_checked+=1
assert max_uv<.00001,(max_uv,uv_checked)
def load(name):
 p=D/(name+'.target');txt=p.read_text();assert 'CC0' in txt,p
 a={}
 for l in txt.splitlines():
  v=l.split()
  if len(v)==4 and v[0].isdigit():a[int(v[0])]=np.array([float(x) for x in v[1:]])
 return a
V=base.copy()
for name,w in [('macrodetails/asian-female-young',.70),('macrodetails/caucasian-female-young',.30),('macrodetails/universal-female-young-averagemuscle-averageweight',1),('head/head-oval',.23)]:
 for i,d in load(name).items():V[i]+=w*d
ys=V[ids,1];scale=1.70/(ys.max()-ys.min());assert .07<scale<.15
print('Topology + native UV fully matched',topology,uv_checked,max_uv,'scale',scale,flush=True)
# Independent native editable morphs, chosen using the original fictional reference manually.
targets=[('chin/chin-triangle',.28),('mouth/mouth-scale-horiz-decr',.38),('mouth/mouth-lowerlip-volume-decr',.58),('mouth/mouth-upperlip-volume-decr',.30),('mouth/mouth-cupidsbow-incr',.42),('mouth/mouth-angles-up',.20),('nose/nose-point-width-decr',.42),('nose/nose-width2-decr',.28),('nose/nose-scale-horiz-decr',.26),('eyes/l-eye-height2-decr',.34),('eyes/r-eye-height2-decr',.34),('eyes/l-eye-eyefold-up',.18),('eyes/r-eye-eyefold-up',.18)]
assert body.data.shape_keys is None
basis=body.shape_key_add(name='Basis • existing V204 organic master',from_mix=False);M=body.matrix_world;I=M.inverted().to_3x3()
world=[M@v.co for v in body.data.vertices]
# True native surface nearest points for attached independent face ornaments and lashes.
face_idx=[i for i,p in enumerate(world) if p.z>.045];T=kdtree.KDTree(len(face_idx))
for i in face_idx:T.insert(world[i],i)
T.balance()
attach=[]
for o in fc.all_objects:
 if o.hide_render or o.type!='MESH' or o.name=='Separate organic eyes' or not any(k in o.name.lower() for k in ('brow','lash','eyelid','wetline','cheek inlay')):continue
 if o.data.shape_keys is not None:continue
 q=o.shape_key_add(name='Basis • original independent face detail',from_mix=False);neighbors=[]
 for v in o.data.vertices:
  p=o.matrix_world@v.co;near=T.find_n(p,4)
  w=[1/max(.0004,di)**2 for _,i,di in near];sw=sum(w)
  neighbors.append([(i,a/sw) for (_,i,di),a in zip(near,w)])
 attach.append((o,q,neighbors))
stats=[]
for name,w in targets:
 src=load(name);deltas={};mx=0;keyname='CC0 anatomy • '+name.split('/')[-1]
 key=body.shape_key_add(name=keyname,from_mix=False)
 for i,d in src.items():
  if i not in idx:continue
  j=idx[i];p=world[j]
  if p.z<.046:continue
  d=Vector((float(d[0])*scale,-float(d[2])*scale,float(d[1])*scale));deltas[j]=d;mx=max(mx,d.length)
  key.data[j].co=basis.data[j].co+I@d
 assert len(deltas)>20,(name,len(deltas))
 for j in range(len(key.data)):
  if j not in deltas:assert (key.data[j].co-basis.data[j].co).length<1e-7
 key.value=w;key.slider_min=0;key.slider_max=1
 follow=0
 for o,q,neighbors in attach:
  inv=o.matrix_world.inverted().to_3x3();actual=[]
  for j,ns in enumerate(neighbors):
   d=sum((deltas.get(i,Vector())*f for i,f in ns),Vector())
   if d.length>.00001:actual.append((j,d))
  if actual:
   k=o.shape_key_add(name=keyname,from_mix=False)
   for j,d in actual:k.data[j].co=q.data[j].co+inv@d
   k.value=w;follow+=len(actual)
 stats.append({'native_target':name,'sha256':hashlib.sha256((D/(name+'.target')).read_bytes()).hexdigest(),'actual_body_key_vertices':len(deltas),'actual_max_displacement_at_selected_weight_mm':mx*w*1000,'selected_weight':w,'actual_independent_mesh_follow_points':follow})
sumd=[Vector() for _ in basis.data]
for key in body.data.shape_keys.key_blocks[1:]:
 for j in range(len(sumd)):
  sumd[j]+=(key.data[j].co-basis.data[j].co)*key.value
assert max(d.length for d in sumd)<.012 and all(d.length<1e-7 for j,d in enumerate(sumd) if world[j].z<.046)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v205r-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v205r.blend'),compress=True)
(R/'native-face-morph-fit-study-v205r.json').write_text(json.dumps({'actual_exact_body_vertex_count':len(ids),'actual_matching_polygon_count':topology,'actual_native_uv_loops_checked':uv_checked,'actual_max_uv_difference':max_uv,'actual_original_unit_scale_m':scale,'native_CC0_source_commit':'a8bc2d54ff0ac92e78ff71431b1023eda42bf482','actual_editable_native_morph_keys':stats,'original_base_geometry_preserved_as_basis':True,'separate_original_eye_globes_preserved':True,'manual_art_direction_not_source_texture_or_biometric':True,'draft_not_accepted':True},indent=2))
