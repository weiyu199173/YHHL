"""Separate the three source-only clay heads into actual independently selectable scenes.
No new facial shape, no previous face data, no reference imagery."""
import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-base-comparison.blend'));main=bpy.context.scene
names=['A_female_base','B_animation_head','C_sculpt_head'];ss=[]
studio=[o for o in main.objects if o.type in ('CAMERA','LIGHT')]
for label in names:
 s=bpy.data.scenes.new(label+' | source-only baseline');s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.world=main.world;s.render.resolution_x=560;s.render.resolution_y=640;s.render.resolution_percentage=100
 for o in main.objects:
  if o.name.startswith(label) or o in studio:s.collection.objects.link(o)
 for o in s.objects:o.hide_render=False;o.hide_viewport=False
 s.camera=main.camera;ss.append(s)
bpy.context.window.scene=ss[0];bpy.data.scenes.remove(main)
# Camera frontal, same actual scale, no old references.
from mathutils import Vector
c=ss[0].camera;c.location=(0,-1.3,-.022);c.rotation_euler=(Vector((0,0,-.022))-c.location).to_track_quat('-Z','Y').to_euler()
bpy.data.orphans_purge(do_recursive=True)
proof={'scenes':[{ 'name':s.name,'objects':[{'name':o.name,'type':o.type,'vertices':len(o.data.vertices)if o.type=='MESH'else None,'polys':len(o.data.polygons)if o.type=='MESH'else None,'morphs':len(o.data.shape_keys.key_blocks)if o.type=='MESH'and o.data.shape_keys else 0,'UV':[x.name for x in o.data.uv_layers]if o.type=='MESH'else []}for o in s.objects]}for s in ss],'image_datablocks':[i.name for i in bpy.data.images],'text_datablocks':[t.name for t in bpy.data.texts],'source_license':'CC0 Blender Studio Human Base Meshes v1.4.1 https://www.blender.org/download/demo-files/','source_zip_SHA256':'811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515','preview_only':True}
assert all(o.name.startswith(tuple(names))or o.type in ('CAMERA','LIGHT')for o in bpy.data.objects)
print("DATA",[(i.name,i.users,bool(i.packed_file))for i in bpy.data.images],[(t.name,t.users,t.use_fake_user)for t in bpy.data.texts],[(x.name,x.filepath)for x in bpy.data.libraries]);
for i in list(bpy.data.images):
 if i.type!="RENDER_RESULT":bpy.data.images.remove(i,do_unlink=True)
for t in list(bpy.data.texts):bpy.data.texts.remove(t,do_unlink=True)
assert not any(i.packed_file for i in bpy.data.images) and not bpy.data.texts and not bpy.data.libraries
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'),compress=True)
p=R/'neutral-head-bases-independent-scenes.blend';proof['blend_bytes']=p.stat().st_size;proof['blend_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();(R/'neutral-head-editable-proof.json').write_text(json.dumps(proof,indent=2));print(proof['blend_bytes'],proof['blend_sha256'],[(s.name,len(s.objects))for s in ss])
