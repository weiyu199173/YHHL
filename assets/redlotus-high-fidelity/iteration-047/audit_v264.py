import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();p=R/'recovered-master-v264.blend';bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene
allowed={'brown_eye.png','eyebrow001.png','eyelashes01.png','ponytail01_diffuse.png','young_lightskinned_female_diffuse3.png'}
prov=json.load(open('directional-map-provenance-v264.json'));new={x['file']:x for x in [v['albedo']for v in prov['families'].values()]+list(prov['normal_maps'].values())}
assert len(new)==8
assert set(im.name for im in bpy.data.images)==allowed|set(new) and not bpy.data.texts and not bpy.data.libraries
images={}
for im in bpy.data.images:
 assert im.packed_file and im.filepath=='//textures/'+im.name
 images[im.name]={'sha256':hashlib.sha256(im.packed_file.data).hexdigest(),'bytes':len(im.packed_file.data),'license':('original mathematically generated maps, project asset' if im.name in new else 'CC0 system assets')}
char=bpy.data.collections['RED LOTUS • editable character']
dg=bpy.context.evaluated_depsgraph_get();meshes=curves=faces=0
for o in char.all_objects:
 assert not o.hide_render
 if o.type=='MESH':
  meshes+=1;ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();faces+=len(me.loop_triangles);ev.to_mesh_clear()
 elif o.type=='CURVE':curves+=1
 else:raise RuntimeError('unexpected character object '+o.name)
hidden=bpy.data.collections['Previous studies • omitted from render (recoverable)']
assert all(o.hide_render and o.hide_viewport for o in hidden.all_objects)
cameras=bpy.data.collections['Cameras • orthographic & close-up']
lights=bpy.data.collections['Physical studio lighting']
result={'blend_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'scene_objects_total':len(s.objects),'character_mesh_objects':meshes,'character_curve_objects':curves,'character_evaluated_mesh_triangles_excluding_curve_conversion':faces,'hidden_study_objects':len(hidden.all_objects),'character_region_collections':len(char.children),'named_new_cameras':sum(o.name.startswith('V30 ') for o in cameras.all_objects),'new_enabled_studio_lights':sum(not o.hide_render for o in lights.all_objects),'images':images,'private_reference_images_embedded':0,'camera_active':s.camera.name,'draft_not_accepted':True}
(R/'master-v264-audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))


