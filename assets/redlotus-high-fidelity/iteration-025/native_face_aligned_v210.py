import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector,kdtree
R=Path.cwd();D=R/'mh-native-morphs'
bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v208.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];M=body.matrix_world;I=M.inverted().to_3x3();basis=body.data.shape_keys.key_blocks[0]
polys=[];group=''
for l in (D/'base.obj').read_text().splitlines():
 a=l.split()
 if not a:continue
 if a[0]=='g':group=' '.join(a[1:])
 elif a[0]=='f' and group=='body':polys.append([int(x.split('/')[0])-1 for x in a[1:]])
ids=sorted({i for f in polys for i in f});idx={i:j for j,i in enumerate(ids)}
assert len(ids)==len(basis.data)==13380 and all(list(p.vertices)==[idx[j] for j in f] for p,f in zip(body.data.polygons,polys))
def load(name):
 q=(D/(name+'.target')).read_text();assert 'CC0' in q
 return {int(v[0]):np.array([float(x) for x in v[1:]]) for l in q.splitlines() if len(v:=l.split())==4 and v[0].isdigit()}
A=load('macrodetails/asian-female-young');C=load('macrodetails/caucasian-female-young');scale=.11112672695836343
P=np.array([list(M@v.co) for v in basis.data]);oldD=np.zeros_like(P)
for i,j in idx.items():
 d=(A.get(i,np.zeros(3))-C.get(i,np.zeros(3)))*.30*scale
 oldD[j]=[d[0],-d[2],d[1]]
anchor=(P[:,2]>.14)&(P[:,2]<.18)&(P[:,1]<-.05)
shift=np.median(oldD[anchor],axis=0);raw=oldD-shift
# Smoothly isolate local cheek and jaw changes from global head translation.
# Keep the entire original eye/eyelid band and the scalp/hardware interface.
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
x,y,z=P.T
mask=smooth((z-.055)/.034)*smooth((.255-z)/.047)*smooth((.012-y)/.05)*smooth((np.abs(z-.163)-.021)/.021)*smooth((.096-np.abs(x))/.030)
raw*=mask[:,None];max_raw=float(np.max(np.linalg.norm(raw,axis=1)));factor=min(1,.005/max(max_raw,1e-9));raw*=factor
keyname='Native face • aligned local phenotype residual';key=body.shape_key_add(name=keyname,from_mix=False);key.value=0
for j,v in enumerate(raw):key.data[j].co=basis.data[j].co+I@Vector(v)
face_ids=[j for j,p in enumerate(P) if p[2]>.045];T=kdtree.KDTree(len(face_ids))
for j in face_ids:T.insert(Vector(P[j]),j)
T.balance();follow=[]
for o in fc.all_objects:
 if o==body or o.type not in ('MESH','CURVE') or not o.data.shape_keys or o.name=='Separate organic eyes':continue
 q=o.data.shape_keys.key_blocks[0];inv=o.matrix_world.inverted().to_3x3();adds=[]
 for j,v in enumerate(q.data):
  p=o.matrix_world@Vector(v.co[:3]);ns=T.find_n(p,4);weights=[1/max(.0004,di)**2 for _,i,di in ns];sw=sum(weights)
  d=sum((Vector(raw[i])*(w/sw) for (_,i,di),w in zip(ns,weights)),Vector())
  if d.length>1e-6:adds.append((j,d))
 if not adds:continue
 k=o.shape_key_add(name=keyname,from_mix=False);k.value=.72
 for j,d in adds:
  if o.type=='CURVE':
   p=q.data[j].co.copy();p.xyz+=inv@d;k.data[j].co=p
  else:k.data[j].co=q.data[j].co+inv@d
 follow.append((o.name,len(adds)))
key.value=.72
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
assert np.max(np.linalg.norm(raw[(z>.142)&(z<.184)],axis=1))<1e-7
assert np.max(np.linalg.norm(raw[z<.046],axis=1))<1e-7
s.render.filepath='//v210-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v210.blend'),compress=True)
(R/'native-face-aligned-study-v210.json').write_text(json.dumps({'source':'V208 and exact native CC0 MakeHuman a8bc2d54ff0ac92e78ff71431b1023eda42bf482','native_anchor_vertices':int(sum(anchor)),'removed_median_translation_mm':list(shift*1000),'native_raw_residual_peak_mm':max_raw*1000,'max_applied_local_delta_mm':float(np.max(np.linalg.norm(raw,axis=1)))*.72*1000,'shape_key_weight':.72,'independent_followers':follow,'eye_band_unchanged':True,'body_unchanged':True,'face_candidate_not_accepted':True},indent=2))
