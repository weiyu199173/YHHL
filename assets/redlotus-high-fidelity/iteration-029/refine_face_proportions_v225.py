import bpy,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector,kdtree
R=Path.cwd();D=R/'mh-native-morphs';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v224.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];M=body.matrix_world;I=M.inverted().to_3x3();basis=body.data.shape_keys.key_blocks[0]
# Manual art direction constrained to authentic native CC0 anatomical targets.
# Preserve primary fictional upper-body design and original independent eyeballs.
# Existing keys adjusted consistently across independent followers.
rebal={'eyebrows-trans-up':.045,'l-eye-height2-decr':.35,'r-eye-height2-decr':.35,'l-eye-corner2-up':.20,'r-eye-corner2-up':.20,'l-cheek-volume-incr':.10,'r-cheek-volume-incr':.10,'l-cheek-trans-up':.27,'r-cheek-trans-up':.27,'chin-height-decr':.30,'chin-width-decr':.31,'chin-triangle':.17,'nose-point-width-decr':.42,'nose-width2-decr':.28,'nose-scale-horiz-decr':.28,'nose-scale-vert-decr':.20,'nose-point-up':.10,'nose-greek-decr':.055}
K=body.data.shape_keys.key_blocks
old_weights={k.name:float(k.value) for k in K[1:]}
objs=[body]+[o for o in fc.all_objects if o.type in ('MESH','CURVE') and o.data.shape_keys and o!=body]
for o in objs:
 if o.name=='Separate organic eyes':continue
 for k in o.data.shape_keys.key_blocks[1:]:
  name=k.name.split(' • ')[-1]
  if name in rebal:k.value=rebal[name]
polys=[];group=''
for l in (D/'base.obj').read_text().splitlines():
 a=l.split()
 if not a:continue
 if a[0]=='g':group=' '.join(a[1:])
 elif a[0]=='f' and group=='body':polys.append([int(x.split('/')[0])-1 for x in a[1:]])
ids=sorted({i for f in polys for i in f});idx={i:j for j,i in enumerate(ids)}
assert len(ids)==len(basis.data)==13380 and all(list(p.vertices)==[idx[j] for j in f] for p,f in zip(body.data.polygons,polys))
P=[M@v.co for v in basis.data];T=kdtree.KDTree(sum(p.z>.045 for p in P))
for j,p in enumerate(P):
 if p.z>.045:T.insert(p,j)
T.balance();scale=.11112672695836343
def load(name):
 f=D/(name+'.target');q=f.read_text();assert 'CC0' in q
 return {int(v[0]):[float(x) for x in v[1:]] for l in q.splitlines() if len(v:=l.split())==4 and v[0].isdigit()},hashlib.sha256(f.read_bytes()).hexdigest()
targets=[('eyes/l-eye-height1-decr',.30,.00110),('eyes/r-eye-height1-decr',.30,.00110)]
stats=[]
for target,value,cap in targets:
 src,sha=load(target);d={}
 for i,v in src.items():
  if i not in idx:continue
  j=idx[i];p=P[j]
  if not .047<p.z<.255:continue
  q=Vector((v[0]*scale,-v[2]*scale,v[1]*scale))
  if q.length>1e-7:d[j]=q
 assert len(d)>10,target
 peak=max(v.length for v in d.values());value=min(value,cap/peak)
 name='Native face • '+target.split('/')[-1];assert name not in K
 k=body.shape_key_add(name=name,from_mix=False);k.value=value
 for j,v in d.items():k.data[j].co=basis.data[j].co+I@v
 follow=0
 for o in objs:
  if o==body or o.name=='Separate organic eyes':continue
  q=o.data.shape_keys.key_blocks[0];inv=o.matrix_world.inverted().to_3x3();adds=[]
  for j,v in enumerate(q.data):
   wp=o.matrix_world@Vector(v.co[:3]);ns=T.find_n(wp,4);weights=[1/max(.0004,di)**2 for _,i,di in ns];sw=sum(weights);a=sum((d.get(i,Vector())*(w/sw) for (_,i,di),w in zip(ns,weights)),Vector())
   if a.length>1e-7:adds.append((j,a))
  if not adds:continue
  k2=o.shape_key_add(name=name,from_mix=False);k2.value=value
  for j,a in adds:
   if o.type=='CURVE':
    p=q.data[j].co.copy();p.xyz+=inv@a;k2.data[j].co=p
   else:k2.data[j].co=q.data[j].co+inv@a
  follow+=len(adds)
 stats.append({'native_target':target,'source_sha256':sha,'native_vertices':len(d),'selected_weight':value,'max_applied_delta_mm':peak*value*1000,'actual_follower_points':follow})
# Evaluate displacement from preceding V224 key weights on exact mesh. 
mx=0;below=0
for j,p in enumerate(P):
 delta=Vector()
 for k in K[1:]:delta+=(k.data[j].co-basis.data[j].co)*(k.value-old_weights.get(k.name,0.))
 val=(M.to_3x3()@delta).length;mx=max(mx,val)
 if p.z<.046:below=max(below,val)
assert below<1e-7 and mx<.005,(below,mx)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
image_hashes={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images}
prior=json.loads((R/'master-v224-audit.json').read_text())['images'];assert image_hashes=={k:v['sha256'] for k,v in prior.items()}
s.render.filepath='//v225-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v225.blend'),compress=True)
(R/'expression-study-v225.json').write_text(json.dumps({'source':'V224 and original native CC0 targets pinned a8bc2d54ff0ac92e78ff71431b1023eda42bf482','actual_native_editable_keys':len(K)-1,'previous_rebalanced_weights':{k:v for k,v in old_weights.items() if k.split(' • ')[-1] in rebal},'new_rebalanced_weights':rebal,'new_anatomical_keys':stats,'actual_max_difference_from_V224_mm':mx*1000,'body_below_head_unchanged_error_mm':below*1000,'independent_original_eyeballs_unchanged':True,'actual_texture_sha256':image_hashes,'draft_not_accepted':True},indent=2))
