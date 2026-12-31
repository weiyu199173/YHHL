import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();o=bpy.context.scene.objects['Continuous organic body and flexible suit'];ks=o.data.shape_keys.key_blocks;b=ks[0];M=o.matrix_world;I=M.to_3x3().inverted()
def s(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def g(t,c,r):return math.exp(-.5*((t-c)/r)**2)
ds=[]
for i,v in enumerate(b.data):
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 x,y,z=M@p;ax=abs(x)
 if not(ax<.020 and -.132<y<-.098 and .113<z<.174):continue
 # Actual surface grid shows round nasal tip maximum projection around z=.125,
 # and the nasal wings at |x| .01-.017. Sculpt live mesh, not screen pixels.
 gate=s((.020-ax)/.007)*s((z-.113)/.007)*s((.174-z)/.009)*s((-.098-y)/.009)
 ala=g(ax,.011,.006)*g(z,.123,.008)*gate*s(ax/.004)
 tip=g(ax,.001,.006)*g(z,.125,.007)*gate
 bridge=g(ax,.003,.007)*g(z,.149,.014)*gate
 d=Vector((-math.copysign(.00215*ala,x),.00155*tip-.00170*bridge+.00050*ala,.00070*tip+.00040*ala))
 if d.length>.000025:ds.append((i,d,(x,y,z)))
assert 50<len(ds)<1000,len(ds)
key=o.shape_key_add(name='V242 • alar taper and nasal bridge transition',from_mix=False)
for i,d,p in ds:key.data[i].co=b.data[i].co+I@d
key.value=1.
info={'parent':'V241','actual_changed_vertices':len(ds),'actual_max_delta_mm':max(d.length for _,d,_ in ds)*1000,'actual_max_inward_mm':max(abs(d.x)for _,d,_ in ds)*1000,'actual_max_anterior_mm':-min(d.y for _,d,_ in ds)*1000,'actual_max_posterior_mm':max(d.y for _,d,_ in ds)*1000,'actual_max_tip_lift_mm':max(d.z for _,d,_ in ds)*1000,'bounds_world_m':[[min(p[k]for _,_,p in ds),max(p[k]for _,_,p in ds)]for k in range(3)],'actual_true_additional_key':key.name,'actual_total_face_keys':len(ks)-1,'all_previous_42_keys_kept':True,'prior_eye_lip_hair_body_hardware_untouched':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
assert len(ks)==44 and key!=b
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v242.blend'),compress=True);(R/'nasal-transition-study-v242.json').write_text(json.dumps(info,indent=2));print(info)
