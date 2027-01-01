import bpy,json,gc
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v264.blend'));s=bpy.context.scene
# Preflight actual V264 master before any upload, with no concurrent Blender process.
import hashlib
p=R/'recovered-master-v264.blend';baseline=json.loads((R/'master-v263-audit.json').read_text())['images']
prov=json.load(open('directional-map-provenance-v264.json'));new=[v['albedo']for v in prov['families'].values()]+list(prov['normal_maps'].values());baseline.update({x['file']:x for x in new})
assert len(new)==8 and len(baseline)==13
assert set(im.name for im in bpy.data.images)==set(baseline) and not bpy.data.texts and not bpy.data.libraries
for im in bpy.data.images:
 assert im.packed_file and im.filepath=='//textures/'+im.name
 assert hashlib.sha256(im.packed_file.data).hexdigest()==baseline[im.name]['sha256']
(R/'texture-scan-v264.json').write_text(json.dumps({'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'five_original_CC0_images_match':True,'original_generated_maps_verified':8,'private_images_embedded':0,'external_libraries':0,'text_datablocks':0},indent=2))
char=bpy.data.collections['RED LOTUS • editable character'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
visible={o.name for o in char.all_objects};assert all(not o.hide_render for o in char.all_objects)
archive_objects=set(arch.all_objects);m=bpy.data.user_map(subset=archive_objects);removed=[]
for o in list(archive_objects):
 if o.name in visible or not o.hide_render or not o.hide_viewport:continue
 users=m.get(o,set());safe=all(x==arch or x==s for x in users)
 if safe and o.users==1:removed.append(o.name)
for name in removed:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
bpy.data.orphans_purge(do_recursive=True);gc.collect()
assert set(o.name for o in char.all_objects)==visible and all(not o.hide_render for o in char.all_objects)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'private-render-copy-v264.blend'),compress=True)
(R/'render-memory-study-v264.json').write_text(json.dumps({'obsolete_hidden_archival_objects_removed_in_disposable_copy':len(removed),'all_visible_character_objects_preserved':len(visible),'master_unchanged':True},indent=2))
