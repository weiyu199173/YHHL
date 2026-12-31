import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();o=bpy.context.scene.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;base=ks[0];M=o.matrix_world.to_3x3()
weights={'mouth-scale-horiz-decr':.54,'mouth-lowerlip-volume-decr':.58,'mouth-upperlip-volume-decr':.52,'mouth-cupidsbow-incr':.22,'mouth-angles-up':.12}
selected={k.name:weights[k.name.split(' • ')[-1]] for k in ks[1:] if k.name.split(' • ')[-1] in weights};assert len(selected)==5
prior={k.name:float(k.value) for k in ks[1:] if k.name in selected};changed=[];maxd=0
for j,v in enumerate(base.data):
 d=Vector()
 for k in ks[1:]:
  if k.name in selected:d+=(k.data[j].co-v.co)*(selected[k.name]-k.value)
 d=M@d
 if d.length>1e-6:changed.append((j,o.matrix_world@v.co,d))
 maxd=max(maxd,d.length)
assert .0015<maxd<.005,(maxd,len(changed))
assert all(.04<p.z<.13 for i,p,d in changed),[(i,p.z)for i,p,d in changed if not .04<p.z<.13][:10]
for k in ks[1:]:
 if k.name in selected:k.value=selected[k.name]
# Only actual editable native mouth keys change; retain the independently sculpted seam closure keys.
assert ks['V223 • localized lip seam concavity'].value==1.;assert ks['V224 • localized lip edge closure'].value==1.
info={'parent':'V236','actual_before_weights':prior,'actual_after_weights':selected,'actual_changed_vertices':len(changed),'actual_max_local_displacement_mm':maxd*1000,'actual_changed_basis_bounds_world_m':[[min(p[i] for _,p,_ in changed),max(p[i] for _,p,_ in changed)]for i in range(3)],'prior_two_lip_seam_keys_retained':True,'independent_eye_brow_hair_body_hardware_preserved':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v237.blend'),compress=True);(R/'mouth-proportion-study-v237.json').write_text(json.dumps(info,indent=2));print(info)
