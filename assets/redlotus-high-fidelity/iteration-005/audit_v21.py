import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();p=R/'recovered-master-v21.blend';bpy.ops.wm.open_mainfile(filepath=str(p))
allowed={'brown_eye.png','eyebrow001.png','eyelashes01.png','ponytail01_diffuse.png','young_lightskinned_female_diffuse3.png'}
assert set(im.name for im in bpy.data.images)==allowed
assert not bpy.data.texts and not bpy.data.libraries
data={}
for im in bpy.data.images:
 assert im.packed_file and im.filepath=='//textures/'+im.name
 data[im.name]={'sha256':hashlib.sha256(im.packed_file.data).hexdigest(),'bytes':len(im.packed_file.data),'license':'CC0 system assets'}
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();faces=0;meshes=0;curves=0
for o in s.objects:
 if o.hide_render:continue
 if o.type=='MESH':meshes+=1;ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();faces+=len(me.loop_triangles);ev.to_mesh_clear()
 elif o.type=='CURVE':curves+=1
out={'blend_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'objects':len(s.objects),'mesh_objects':meshes,'curve_objects':curves,'evaluated_mesh_triangles_excluding_curve_conversion':faces,'images':data}
(R/'master-v21-audit.json').write_text(json.dumps(out,indent=2))
print(out)
