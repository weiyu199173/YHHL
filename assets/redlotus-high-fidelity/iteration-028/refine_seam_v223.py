import bpy,json,math,hashlib
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v221.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;b=ks[0];mask=o.data.color_attributes['MakeupMasksV11'];M=o.matrix_world;inv=M.to_3x3().inverted()
changed=[]
for i,v in enumerate(b.data):
 if mask.data[i].color[1]<.65:continue
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 p=M@p;x,y,z=p
 if abs(x)>.024 or not(-.116<y<-.101) or not(.085<z<.098):continue
 center=.0907+.0010*(abs(x)/.024)**2
 w=math.exp(-.5*((z-center)/.00135)**2)*math.exp(-(abs(x)/.020)**4)
 if w<.08:continue
 d=.00105*w
 changed.append((i,d,tuple(p)))
assert 20<len(changed)<300,len(changed)
q=o.shape_key_add(name='V223 • localized lip seam concavity',from_mix=False)
for i,d,p in changed:q.data[i].co=b.data[i].co+inv@Vector((0,-d,0))
q.value=1
bounds=[[min(z[2][k] for z in changed),max(z[2][k] for z in changed)] for k in range(3)]
info={'parent':'V221','purpose':'soften recessed mouth seam after color-isolation diagnostics','actual_base_vertices_modified':len(changed),'maximum_world_forward_delta_m':max(x[1] for x in changed),'geometry_bounds_world_m':bounds,'preserved_original_34_native_keys':True,'new_reversible_shape_key':q.name,'packed_hashes':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'candidate_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v223.blend'),compress=True);(R/'seam-study-v223.json').write_text(json.dumps(info,indent=2));print(info)
