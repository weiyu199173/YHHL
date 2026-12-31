import bpy,json,gc
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v120r.blend'));s=bpy.context.scene
char=bpy.data.collections['RED LOTUS • editable character'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
visible={o.name for o in char.all_objects};assert all(not o.hide_render for o in char.all_objects)
archive_objects=set(arch.all_objects);m=bpy.data.user_map(subset=archive_objects);removed=[]
# Remove obsolete archive-only objects in temporary render source. Keep all hidden objects referenced by any
# material, scene, current mesh object, modifier etc outside the old collection. No visible objects removed.
for o in list(archive_objects):
 if o.name in visible or not o.hide_render or not o.hide_viewport:continue
 users=m.get(o,set())
 safe=all(x==arch or x==s for x in users)
 if safe and o.users==1:removed.append(o.name)
for name in removed:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
bpy.data.orphans_purge(do_recursive=True);gc.collect()
assert set(o.name for o in char.all_objects)==visible and all(not o.hide_render for o in char.all_objects)
# This disposable copy is not the editable packed master. Saving releases archived-only geometry on fresh reopen.
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'private-render-copy-v120r.blend'),compress=True)
(R/'render-memory-study-v120r.json').write_text(json.dumps({'obsolete_hidden_archival_objects_removed_in_disposable_copy':len(removed),'all_visible_character_objects_preserved':len(visible),'master_unchanged':True},indent=2))
