import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();o=bpy.context.scene.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;base=ks[0];M=o.matrix_world;inv=M.to_3x3().inverted()
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
delta=[]
# Use actual evaluated native face coordinates, and constrain the inner
# mouth neighborhood rather than altering the entire lower face. Prior lip
# edge-closure geometry stays active and the midline is stationary.
for i,v in enumerate(base.data):
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 x,y,z=M@p;ax=abs(x)
 if not(ax<.028 and -.126<y<-.082 and .069<z<.112):continue
 gate=smooth((.028-ax)/.008)*smooth((-.082-y)/.015)*smooth((z-.069)/.010)*smooth((.112-z)/.008)
 # Lips are vertically larger than desired after native width reduction.
 # Taper upper and lower vermilion around the existing closed seam (z=.0915).
 dz=-.23*(z-.0915)*gate
 if abs(dz)>1e-5:delta.append((i,Vector((0,0,dz)),(x,y,z)))
assert 50<len(delta)<1200,len(delta)
key=o.shape_key_add(name='V239 • localized vertical vermilion refinement',from_mix=False)
for i,d,p in delta:key.data[i].co=base.data[i].co+inv@d
key.value=1.
info={'parent':'V238','actual_changed_base_vertices':len(delta),'actual_max_delta_mm':max(d.length for _,d,p in delta)*1000,'actual_bounds_world_m':[[min(p[i]for _,d,p in delta),max(p[i]for _,d,p in delta)]for i in range(3)],'actual_true_additional_shape_key':key.name,'actual_total_face_keys':len(ks)-1,'prior_lip_seam_keys_preserved':True,'hair_eye_body_hardware_preserved':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
assert len(ks)==42 and key!=base
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v239.blend'),compress=True);(R/'vermilion-study-v239.json').write_text(json.dumps(info,indent=2));print(info)
