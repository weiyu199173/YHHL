import bpy,json,gc
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v249.blend'));s=bpy.context.scene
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
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'private-render-copy-v249.blend'),compress=True)
(R/'render-memory-study-v249.json').write_text(json.dumps({'obsolete_hidden_archival_objects_removed_in_disposable_copy':len(removed),'all_visible_character_objects_preserved':len(visible),'master_unchanged':True},indent=2))
