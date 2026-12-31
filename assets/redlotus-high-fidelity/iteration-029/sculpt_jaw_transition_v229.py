import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v227.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;b=ks[0];M=o.matrix_world;inv=M.to_3x3().inverted();changes=[]
# V228 native whole-head reweight widened a fixed lower-face render contour.
# Local 3D mandible sculpt instead: inward at lower cheek, lift rear jaw angle,
# blend to zero near lips, neck, ears and other mechanical system attachments.
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
for i,v in enumerate(b.data):
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 x,y,z=M@p;ax=abs(x)
 if not(.022<ax<.091 and -.116<y<-.018 and .048<z<.130):continue
 gate=smooth((ax-.022)/.012)*smooth((.091-ax)/.012)*smooth((z-.048)/.012)*smooth((.130-z)/.012)*smooth((-.018-y)/.018)
 lateral=.00335*math.exp(-.5*((ax-.054)/.020)**2)*math.exp(-.5*((z-.083)/.022)**2)*math.exp(-.5*((y+.078)/.029)**2)*gate
 lift=.00275*math.exp(-.5*((ax-.063)/.017)**2)*math.exp(-.5*((z-.069)/.013)**2)*math.exp(-.5*((y+.045)/.022)**2)*gate
 d=Vector((-math.copysign(lateral,x),0.,lift))
 if d.length<.00008:continue
 changes.append((i,d,(x,y,z)))
assert 50<len(changes)<1800,len(changes)
key=o.shape_key_add(name='V229 • localized tapered mandibular transition',from_mix=False)
for i,d,p in changes:key.data[i].co=b.data[i].co+inv@d
key.value=1
hashes={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images};assert len(hashes)==5
info={'parent':'V227','reason':'alternative to V228 whole-head reweight, localized cheek and jaw instead','actual_base_vertices_modified':len(changes),'max_actual_delta_mm':max(d.length for _,d,_ in changes)*1000,'max_inward_mm':max(abs(d.x) for _,d,_ in changes)*1000,'max_lift_mm':max(d.z for _,d,_ in changes)*1000,'bounds_world_m':[[min(p[k] for _,_,p in changes),max(p[k] for _,_,p in changes)]for k in range(3)],'new_reversible_key':key.name,'preserved_prior_keys':len(ks)-2,'five_original_packed_texture_sha256':hashes,'untouched_lips_eye_body_and_mechanical_parts':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v229.blend'),compress=True);(R/'jaw-transition-study-v229.json').write_text(json.dumps(info,indent=2));print(info)
