import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector,kdtree
R=Path.cwd();s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];M=body.matrix_world;K=body.data.shape_keys.key_blocks;basis=K[0]
weights={'l-eye-height2-decr':.83,'r-eye-height2-decr':.83,'l-eye-height1-decr':.72,'r-eye-height1-decr':.72,'l-eye-epicanthus-in':.25,'r-eye-epicanthus-in':.25}
original={k.name:k.value for k in K[1:]}
selected={k.name:w for k in K[1:] if (w:=weights.get(k.name.split(' • ')[-1])) is not None};assert len(selected)==6
P=[];D=[]
for i,v in enumerate(basis.data):
 p=v.co.copy();d=Vector()
 for k in K[1:]:
  delta=k.data[i].co-v.co;p+=delta*k.value
  if k.name in selected:d+=delta*(selected[k.name]-k.value)
 P.append(M@p);D.append(M.to_3x3()@d)
mx=max(d.length for d in D);assert mx<.0045,mx
assert max(d.length for p,d in zip(P,D) if p.z<.04)<1e-7
# Make eye/face semantic model changes only, preserve both eyeballs. Carry
# existing rig follower shape keys, and propagate the local deformation to
# actual unkeyed upper/lower eyelash curve points via interpolated mesh deltas.
T=kdtree.KDTree(sum(.11<p.z<.22 for p in P))
for i,p in enumerate(P):
 if .11<p.z<.22:T.insert(p,i)
T.balance()
followers={}
for o in fc.all_objects:
 if o==body or o.name=='Separate organic eyes':continue
 if o.type not in ('MESH','CURVE'):continue
 if not any(t in o.name.lower() for t in ['lash','wetline','brow']):continue
 n=0
 if o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks[1:]:
   if k.name in selected:k.value=selected[k.name];n+=1
  followers[o.name]={'key_updates':n}
 elif o.type=='CURVE':
  # Only actual local surface followers are carried, not face hardware.
  inv=o.matrix_world.to_3x3().inverted()
  for sp in o.data.splines:
   if sp.type!='POLY':continue
   for v in sp.points:
    p=o.matrix_world@Vector(v.co[:3]);ns=T.find_n(p,4)
    ww=[1/max(.00025,t[2])**2 for t in ns];sw=sum(ww)
    delta=sum((D[i]*(w/sw) for (_,i,_),w in zip(ns,ww)),Vector())
    if delta.length>1e-6:
     v.co.xyz+=inv@delta;n+=1
  followers[o.name]={'actual_curve_points_adjusted':n}
for k in K[1:]:
 if k.name in selected:k.value=selected[k.name]
# Actual facial mesh local shape from original licensed morph keys, no image projection.
info={'source':'V231','native_weights_before':{k:float(original[k]) for k in selected},'native_weights_after':selected,'actual_max_world_displacement_mm':mx*1000,'actual_changed_vertices':sum(x.length>1e-6 for x in D),'unchanged_body_below_head':True,'independent_eyeballs_unchanged':True,'real_followers':followers,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v232.blend'),compress=True)
(R/'eye-opening-study-v232.json').write_text(json.dumps(info,indent=2));print(info)
