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
 if not(ax<.045 and -.126<y<-.055 and .055<z<.081):continue
 # The measured V240 front profile has a relatively flat anterior chin.
 # Round the mental contour and gently tighten the lower frontal silhouette.
 gate=s((.045-ax)/.012)*s((z-.055)/.006)*s((.081-z)/.006)*s((-.055-y)/.020)
 inward=g(ax,.023,.013)*g(z,.068,.011)*gate*s(ax/.007)
 center=g(ax,0,.016)*g(z,.069,.010)*gate
 underside=g(ax,.004,.022)*g(z,.062,.007)*gate
 d=Vector((-math.copysign(.0023*inward,x),.00185*center,.0015*underside))
 if d.length>.00002:ds.append((i,d,(x,y,z)))
assert 50<len(ds)<1000,len(ds)
key=o.shape_key_add(name='V243 • rounded mental contour and chin taper',from_mix=False)
for i,d,p in ds:key.data[i].co=b.data[i].co+I@d
key.value=1.
info={'parent':'V242','actual_changed_vertices':len(ds),'actual_max_delta_mm':max(d.length for _,d,_ in ds)*1000,'actual_max_inward_mm':max(abs(d.x)for _,d,_ in ds)*1000,'actual_max_posterior_mm':max(d.y for _,d,_ in ds)*1000,'actual_max_upward_mm':max(d.z for _,d,_ in ds)*1000,'bounds_world_m':[[min(p[k]for _,_,p in ds),max(p[k]for _,_,p in ds)]for k in range(3)],'actual_true_additional_key':key.name,'actual_total_face_keys':len(ks)-1,'all_previous_43_keys_kept':True,'prior_eye_lip_hair_body_hardware_untouched':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
assert len(ks)==45 and key!=b
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v243.blend'),compress=True);(R/'mental-contour-study-v243.json').write_text(json.dumps(info,indent=2));print(info)
