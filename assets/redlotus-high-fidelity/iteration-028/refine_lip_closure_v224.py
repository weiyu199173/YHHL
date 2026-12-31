import bpy,json,math,hashlib
from mathutils import Vector
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v223.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;b=ks[0];mask=o.data.color_attributes['MakeupMasksV11'];M=o.matrix_world;inv=M.to_3x3().inverted();changed=[]
# Ray comparison of V221 demonstrated actual open slit: lateral rays reached rear surface
# ~ -0.015m rather than exterior lips near -0.106m. Use reversible vertical lip-edge closure.
for i,v in enumerate(b.data):
 if mask.data[i].color[1]<.65:continue
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 p=M@p;x,y,z=p
 if abs(x)>.024 or not(-.118<y<-.100) or not(.085<z<.098):continue
 center=.0905+.00145*(abs(x)/.024)**2
 dz=z-center
 # Bring both sides of actual inner lip edge toward seam while leaving outer vermilion intact.
 w=math.exp(-.5*(dz/.00165)**2)*math.exp(-(abs(x)/.022)**6)
 if w<.08 or abs(dz)<.00008:continue
 d=-math.copysign(min(.00073*w,abs(dz)*.82),dz)
 changed.append((i,d,tuple(p)))
assert 30<len(changed)<300,len(changed)
q=o.shape_key_add(name='V224 • localized lip edge closure',from_mix=False)
for i,d,p in changed:q.data[i].co=b.data[i].co+inv@Vector((0,0,d))
q.value=1
bounds=[[min(z[2][k] for z in changed),max(z[2][k] for z in changed)] for k in range(3)]
info={'parent':'V223','purpose':'soften actual mouth opening by vertical local closure; no texture change','actual_base_vertices_modified':len(changed),'maximum_world_vertical_delta_m':max(abs(x[1]) for x in changed),'geometry_bounds_world_m':bounds,'preserved_previous_keys':len(ks)-2,'new_reversible_shape_key':q.name,'packed_hashes':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'candidate_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v224.blend'),compress=True);(R/'lip-closure-study-v224.json').write_text(json.dumps(info,indent=2));print(info)
