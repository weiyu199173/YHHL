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
 if not(.025<ax<.078 and -.126<y<-.047 and .091<z<.155):continue
 gate=s((ax-.025)/.011)*s((.078-ax)/.014)*s((z-.091)/.012)*s((.155-z)/.011)*s((-.047-y)/.019)
 upper=g(ax,.047,.014)*g(z,.137,.012)*gate
 lower=g(ax,.049,.016)*g(z,.110,.013)*gate
 # Paired malar prominence and submalar transition: avoid flattening the
 # whole face, preserve cheekbone width and the implant/eye boundary.
 d=Vector((-math.copysign(.0024*lower,x),-.00265*upper+.00315*lower,.00065*upper))
 if d.length>.000035:ds.append((i,d,(x,y,z)))
assert 70<len(ds)<1600,len(ds)
key=o.shape_key_add(name='V241 • anatomic malar and submalar transition',from_mix=False)
for i,d,p in ds:key.data[i].co=b.data[i].co+I@d
key.value=1.
info={'parent':'V240','actual_changed_vertices':len(ds),'actual_max_delta_mm':max(d.length for _,d,_ in ds)*1000,'actual_max_anterior_mm':-min(d.y for _,d,_ in ds)*1000,'actual_max_posterior_mm':max(d.y for _,d,_ in ds)*1000,'actual_max_inward_mm':max(abs(d.x) for _,d,_ in ds)*1000,'bounds_world_m':[[min(p[k]for _,_,p in ds),max(p[k]for _,_,p in ds)]for k in range(3)],'actual_true_additional_key':key.name,'actual_total_face_keys':len(ks)-1,'all_previous_41_keys_kept':True,'body_and_distinct_hardware_untouched':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
assert len(ks)==43 and key!=b
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v241.blend'),compress=True);(R/'malar-study-v241.json').write_text(json.dumps(info,indent=2));print(info)
