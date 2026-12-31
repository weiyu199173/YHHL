import bpy,json,hashlib,os
from pathlib import Path
from mathutils import Vector
R=Path.cwd();parent=os.environ.get('RL_PARENT','v227');bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-{parent}.blend'));body=bpy.data.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament'];M=body.matrix_world;K=body.data.shape_keys.key_blocks;basis=K[0]
# Reference has a gently tapered, not razor-sharp, lower face. Increase actual
# native jaw shape with bounded displacement; keep all eyes, nasal profile and lips.
rebal={'soft-jaw-shape':.88,'chin-width-decr':.50,'chin-triangle':.30,'chin-height-decr':.22,'head-oval':.28,'l-cheek-volume-incr':.055,'r-cheek-volume-incr':.055,'l-cheek-trans-up':.33,'r-cheek-trans-up':.33}
old={k.name:float(k.value) for k in K[1:]}; objs=[body]+[o for o in fc.all_objects if o.type in ('MESH','CURVE') and o.data.shape_keys and o!=body and o.name!='Separate organic eyes']
for o in objs:
 for k in o.data.shape_keys.key_blocks[1:]:
  name=k.name.split(' • ')[-1]
  if name in rebal:k.value=rebal[name]
mx=below=0;region=[]
for j,v in enumerate(basis.data):
 p=M@v.co;delta=Vector()
 for k in K[1:]:delta+=(k.data[j].co-v.co)*(k.value-old.get(k.name,0.))
 br=M.to_3x3()@delta;val=br.length
 if val>1e-7:region.append(p)
 mx=max(mx,val)
 if p.z<.046:below=max(below,val)
assert below<1e-7 and mx<.005,(mx,below)
hashes={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images};assert len(hashes)==5
info={'parent':parent,'old_weights':{k:v for k,v in old.items() if k.split(' • ')[-1] in rebal},'new_weights':rebal,'actual_changed_base_vertices':len(region),'actual_max_difference_mm':mx*1000,'body_below_head_unchanged_mm':below*1000,'changed_region_world_m':[[min(p[i] for p in region),max(p[i] for p in region)] for i in range(3)],'independent_eyeballs_unchanged':True,'actual_shape_key_count':len(K)-1,'five_packed_image_sha':hashes,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v228.blend'),compress=True);(R/'lower-face-study-v228.json').write_text(json.dumps(info,indent=2));print(info)
