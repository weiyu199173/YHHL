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
# New user-approved original face option, not forced to replicate the concept's five features.
# Mature native CC0 anatomy morphs art directed toward a soft oval adult East Asian look.
targets=[
 ('variant/soft-jaw-shape',.45),('variant/native-asian-phenotype-face-only',.14),
 ('chin/chin-height-decr',.34),('head/head-oval',.10),
 ('cheek/l-cheek-volume-incr',.20),('cheek/r-cheek-volume-incr',.20),
 ('cheek/l-cheek-trans-up',.22),('cheek/r-cheek-trans-up',.22),
 ('mouth/mouth-scale-horiz-decr',.26),('mouth/mouth-lowerlip-volume-decr',.23),
 ('mouth/mouth-upperlip-volume-decr',.14),('mouth/mouth-cupidsbow-incr',.45),('mouth/mouth-angles-up',.46),
 ('nose/nose-point-width-decr',.36),('nose/nose-width2-decr',.22),('nose/nose-scale-horiz-decr',.25),
 ('nose/nose-scale-vert-decr',.36),('nose/nose-point-up',.25),('nose/nose-greek-decr',.16),
 ('eyes/l-eye-height2-decr',.16),('eyes/r-eye-height2-decr',.16),
 ('eyes/l-eye-corner2-up',.42),('eyes/r-eye-corner2-up',.42),
 ('eyes/l-eye-eyefold-convex',.28),('eyes/r-eye-eyefold-convex',.28),
 ('eyes/l-eye-bag-decr',.48),('eyes/r-eye-bag-decr',.48),
 ('eyebrows/eyebrows-trans-up',.32)]
assert body.data.shape_keys is None
basis=body.shape_key_add(name='Basis • existing V204 organic master',from_mix=False);M=body.matrix_world;I=M.inverted().to_3x3()
world=[M@v.co for v in body.data.vertices]
# True native surface nearest points for attached independent face ornaments and lashes.
face_idx=[i for i,p in enumerate(world) if p.z>.045];T=kdtree.KDTree(len(face_idx))
for i in face_idx:T.insert(world[i],i)
T.balance()
attach=[];skipped=[]
for o in fc.all_objects:
 if o.hide_render or o.type not in ('MESH','CURVE') or o.name=='Separate organic eyes' or not any(k in o.name.lower() for k in ('brow','lash','eyelid','wetline','cheek inlay')):continue
 if o.data.shape_keys is not None:continue
 if o.type=='CURVE' and any(sp.type!='POLY' for sp in o.data.splines):skipped.append(o.name);continue
 q=o.shape_key_add(name='Basis • original independent face detail',from_mix=False);neighbors=[]
 coords=[v.co.copy() for v in o.data.vertices] if o.type=='MESH' else [Vector(p.co[:3]) for sp in o.data.splines for p in sp.points]
 if len(q.data)!=len(coords):skipped.append(o.name);o.shape_key_clear();continue
 for c in coords:
  p=o.matrix_world@c;near=T.find_n(p,4);w=[1/max(.0004,di)**2 for _,i,di in near];sw=sum(w)
  neighbors.append([(i,a/sw) for (_,i,di),a in zip(near,w)])
 attach.append((o,q,neighbors))
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
oldbody=json.loads((R/'face-baseline-coordinates-v198.json').read_text())['Continuous organic body and flexible suit']['actual_face_coordinates_world_m']
oldcoord={i:Vector((x,y,z)) for i,x,y,z in oldbody}
asf=load('macrodetails/asian-female-young');caf=load('macrodetails/caucasian-female-young')
stats=[];created=[]
for name,w in targets:
 deltas={};keyname='Native face • '+name.split('/')[-1]
 if name=='variant/soft-jaw-shape':
  for j,p in oldcoord.items():
   q=world[j];d=p-q
   if q.z<.054 or q.z>.159 or q.y>.05:continue
   if d.length>.00001:deltas[j]=d
 else:
  if name=='variant/native-asian-phenotype-face-only':
   src={i:asf.get(i,np.zeros(3))-caf.get(i,np.zeros(3)) for i in set(asf)|set(caf)}
  else:src=load(name)
  for i,d in src.items():
   if i not in idx:continue
   j=idx[i];p=world[j]
   if p.z<.046 or p.z>.268:continue
   d=Vector((float(d[0])*scale,-float(d[2])*scale,float(d[1])*scale))
   if name.startswith('variant/') or name.startswith('head/'):
    d*=sm((p.z-.046)/.027)*sm((.268-p.z)/.035)*sm((.020-p.y)/.057)
   if d.length>.000001:deltas[j]=d
 assert len(deltas)>15,(name,len(deltas))
 key=body.shape_key_add(name=keyname,from_mix=False);mx=0
 for j,d in deltas.items():key.data[j].co=basis.data[j].co+I@d;mx=max(mx,d.length)
 for j in range(len(key.data)):
  if j not in deltas:assert (key.data[j].co-basis.data[j].co).length<1e-7
 key.value=0;key.slider_min=0;key.slider_max=1;keys=[key];follow=0
 for o,q,neighbors in attach:
  inv=o.matrix_world.inverted().to_3x3();actual=[]
  for j,ns in enumerate(neighbors):
   d=sum((deltas.get(i,Vector())*f for i,f in ns),Vector())
   if d.length>.00001:actual.append((j,d))
  if actual:
   k=o.shape_key_add(name=keyname,from_mix=False)
   for j,d in actual:k.data[j].co=q.data[j].co+inv@d
   for j in range(len(k.data)):
    if j not in {i for i,d in actual}:assert (k.data[j].co-q.data[j].co).length<1e-7
   k.value=0;keys.append(k);follow+=len(actual)
 src_sha=None if name.startswith('variant/') else hashlib.sha256((D/(name+'.target')).read_bytes()).hexdigest()
 stats.append({'native_target':name,'sha256':src_sha,'actual_body_key_vertices':len(deltas),'actual_max_displacement_at_requested_weight_mm':mx*w*1000,'requested_weight':w,'actual_independent_mesh_curve_follow_points':follow})
 created.append((keys,w,mx))
sumd=[Vector() for _ in basis.data]
for keys,w,mx in created:
 key=keys[0]
 for j in range(len(sumd)):sumd[j]+=(key.data[j].co-basis.data[j].co)*w
peak=max(d.length for d in sumd);factor=min(1,.0105/max(peak,.000001))
for (keys,w,mx),st in zip(created,stats):
 for key in keys:key.value=w*factor
 st['actual_selected_weight']=w*factor;st['actual_max_displacement_at_selected_weight_mm']=mx*w*factor*1000
assert peak*factor<.012 and all(d.length<1e-7 for j,d in enumerate(sumd) if world[j].z<.046)
# Verify actual shape-key evaluated base geometry before any subdivision. This detects accumulation
# or accidental defaults rather than merely counting keys.
modstates=[(m,m.show_viewport) for m in body.modifiers]
for mod,state in modstates:mod.show_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);m=ev.to_mesh()
assert len(m.vertices)==len(basis.data);evaldiff=max((v.co-(basis.data[j].co+sumd[j]*factor)).length for j,v in enumerate(m.vertices));ev.to_mesh_clear()
for mod,state in modstates:mod.show_viewport=state
assert evaldiff<.000015,evaldiff
print('real combined displacement mm',peak*factor*1000,'evaluated base error mm',evaldiff*1000,'weights factor',factor,'attachments',len(attach),'skipped',skipped,flush=True)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v206-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v206.blend'),compress=True)
(R/'native-face-morph-fit-study-v206.json').write_text(json.dumps({'actual_exact_body_vertex_count':len(ids),'actual_matching_polygon_count':topology,'actual_native_uv_loops_checked':uv_checked,'actual_max_uv_difference':max_uv,'actual_original_unit_scale_m':scale,'native_CC0_source_commit':'a8bc2d54ff0ac92e78ff71431b1023eda42bf482','actual_editable_native_morph_keys':stats,'actual_combined_max_displacement_mm':peak*factor*1000,'actual_evaluated_shape_key_base_error_mm':evaldiff*1000,'actual_attachment_objects':len(attach),'actual_skipped_nonpoly_curve_names':skipped,'weight_normalization_factor':factor,'original_base_geometry_preserved_as_basis':True,'separate_original_eye_globes_preserved':True,'manual_art_direction_not_source_texture_or_biometric':True,'draft_not_accepted':True},indent=2))
