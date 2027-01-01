import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();p=R/'neutral-head-bases-independent-scenes.blend';bpy.ops.wm.open_mainfile(filepath=str(p));j=json.loads((R/'neutral-head-editable-proof.json').read_text())
assert len(bpy.data.scenes)==3 and [len(s.objects)for s in bpy.data.scenes]==[7,9,9]
assert all(o.name.startswith(('A_female_base','B_animation_head','C_sculpt_head'))or o.type in ('CAMERA','LIGHT')for o in bpy.data.objects)
assert not bpy.data.texts and not bpy.data.libraries and not any(i.packed_file for i in bpy.data.images)
for sc in bpy.data.scenes:
 tag=sc.name.split(' | ')[0];assert all(o.name.startswith(tag)or o.type in ('CAMERA','LIGHT')for o in sc.objects)
 assert all(not o.data.shape_keys for o in sc.objects if o.type=='MESH')
j['image_datablocks']=[i.name for i in bpy.data.images];j['text_datablocks']=[i.name for i in bpy.data.texts];j['external_libraries']=len(bpy.data.libraries);j['packed_images']=sum(bool(i.packed_file)for i in bpy.data.images);j['reopened_source_scene_isolation_verified']=True;j['raw_zip_sha256']='811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515';j['blend_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(R/'neutral-head-editable-proof.json').write_text(json.dumps(j,indent=2));print(j['blend_sha256'],j['packed_images'],[(s.name,len(s.objects))for s in bpy.data.scenes])
