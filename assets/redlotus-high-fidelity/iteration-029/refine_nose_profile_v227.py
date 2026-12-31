import bpy,json,math,hashlib,os
from mathutils import Vector
from pathlib import Path
R=Path.cwd();parent=os.environ.get('RL_PARENT','v226');bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-{parent}.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;b=ks[0];M=o.matrix_world;inv=M.to_3x3().inverted();changes=[]
# Existing native target bounds: center bridge Z150–169mm, tip Z116–133mm,
# actual anterior nose surface Y -123 to -104mm. Soft local bridge and tip
# carve independently of jaw, eyes, nasal alae and the lip seam.
for i,v in enumerate(b.data):
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 x,y,z=M@p
 if abs(x)>.018 or not(-.132<y<-.101) or not(.115<z<.174):continue
 central=math.exp(-.5*(x/.0055)**2)
 bridge=.00225*central*math.exp(-.5*((z-.153)/.0120)**2)
 tip=.00140*math.exp(-.5*(x/.0065)**2)*math.exp(-.5*((z-.126)/.0052)**2)
 # Gradually taper outside true front-facing nasal area; avoid sudden edge.
 taper=max(0.,min(1.,(-y-.101)/.006))*max(0.,min(1.,(.174-z)/.006))*max(0.,min(1.,(z-.115)/.004))
 d=(bridge+tip)*taper
 if d<.00007:continue
 changes.append((i,d,(x,y,z)))
assert 30<len(changes)<600,len(changes)
key=o.shape_key_add(name='V227 • organic nasal bridge and tip profile',from_mix=False)
for i,d,p in changes:key.data[i].co=b.data[i].co+inv@Vector((0.,-d,0.))
key.value=1
hashes={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images};assert len(hashes)==5
info={'parent':parent,'actual_base_vertices_modified':len(changes),'max_actual_forward_delta_mm':max(d for _,d,_ in changes)*1000,'bounds_world_m':[[min(p[k] for _,_,p in changes),max(p[k] for _,_,p in changes)]for k in range(3)],'new_reversible_key':key.name,'preserved_prior_keys':len(ks)-2,'five_original_packed_texture_sha256':hashes,'untouched_body_eyes_mechanical_parts':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v227.blend'),compress=True);(R/'nose-profile-study-v227.json').write_text(json.dumps(info,indent=2));print(info)
