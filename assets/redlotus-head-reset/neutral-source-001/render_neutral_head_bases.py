"""Independent source-only official CC0 head candidate comparison.
No old KouWen/Red Lotus head, no old morph, no private reference image projected.
Preview cut/smoothing is non-destructive to the downloaded original."""
import bpy,json,math,hashlib
from mathutils import Vector
from pathlib import Path
R=Path.cwd();source=next(R.glob('official-bundle/*/*.blend'));bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
# Actual base source geometry; deliberately do not use prior head.
specs=[('A_female_base','GEO-body_female_realistic',['GEO-body_female_realistic.eye.L','GEO-body_female_realistic.eye.R']),('B_animation_head','GEO-head_animation_realistic',['GEO-head_animation_realistic.sclera.L','GEO-head_animation_realistic.sclera.R','GEO-head_animation_realistic.iris.L','GEO-head_animation_realistic.iris.R']),('C_sculpt_head','GEO-head_sculpting_realistic',['GEO-head_sculpting_realistic.sclera.L','GEO-head_sculpting_realistic.sclera.R','GEO-head_sculpting_realistic.iris.L','GEO-head_sculpting_realistic.iris.R'])]
newscene=bpy.data.scenes.new('Independent neutral head base comparison')
groups=[];proof=[]
def clay(name,color,rough=.64):
 ma=bpy.data.materials.new(name);ma.use_nodes=True;p=ma.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.25;return ma
skin=clay('Neutral sculpt clay',(.60,.47,.39));sclera=clay('Neutral eyeball clay',(.72,.68,.63),.43);iris=clay('Neutral iris contrast',(.24,.19,.15),.5)
for label,head_name,eye_names in specs:
 head=bpy.data.objects[head_name];eye_objs=[bpy.data.objects[x]for x in eye_names];eye_mid=sum([x.matrix_world.translation for x in eye_objs[:2]],Vector())/2
 # Source coordinates in meters, no anisotropic scaling. Normalize only translation
 # by each independent source eyeball center. Keep source local topology in preview.
 cut=eye_mid.z-.157
 ids=[v.index for v in head.data.vertices if (head.matrix_world@v.co).z>=cut]
 use=set(ids);faces=[p for p in head.data.polygons if all(i in use for i in p.vertices)];used=sorted({i for p in faces for i in p.vertices});mp={i:k for k,i in enumerate(used)}
 me=bpy.data.meshes.new(label+' – source topology head subset');me.from_pydata([head.matrix_world@head.data.vertices[i].co-eye_mid for i in used],[],[tuple(mp[i]for i in p.vertices)for p in faces]);me.update()
 uv=me.uv_layers.new(name='UVMap')
 for q,p in zip(me.polygons,faces):
  for l,r in zip(q.loop_indices,p.loop_indices):uv.data[l].uv=head.data.uv_layers[0].data[r].uv
  q.use_smooth=True
 ob=bpy.data.objects.new(label+' neutral head subset',me);newscene.collection.objects.link(ob);me.materials.append(skin)
 sub=ob.modifiers.new('Preview smooth subdivision – source topology intact','SUBSURF');sub.levels=2;sub.render_levels=2
 group=[ob];meta=[]
 for e in eye_objs:
  mm=e.data.copy();mm.transform(e.matrix_world);mm.transform(__import__('mathutils').Matrix.Translation(-eye_mid));oo=bpy.data.objects.new(label+' '+e.name,mm);newscene.collection.objects.link(oo);mm.materials.clear();mm.materials.append(iris if '.iris.'in e.name else sclera)
  for p in mm.polygons:p.use_smooth=True
  group.append(oo);meta.append({'source_name':e.name,'source_vertices':len(e.data.vertices),'source_polys':len(e.data.polygons),'normalized_world_center':list(e.matrix_world.translation-eye_mid)})
 groups.append(group)
 proof.append({'candidate':label,'source_mesh':head.name,'source_body_or_head_vertices':len(head.data.vertices),'source_body_or_head_polygons':len(head.data.polygons),'head_subset_base_vertices':len(me.vertices),'head_subset_base_polygons':len(me.polygons),'uv_layer':me.uv_layers[0].name,'source_had_morphs':bool(head.data.shape_keys),'old_face_morphs_used':0,'source_cut_z_m':cut,'eyes':meta,'head_bounds_m':[[min(v.co[i]for v in me.vertices)for i in range(3)],[max(v.co[i]for v in me.vertices)for i in range(3)]]})
# New scene exclusively includes base head subsets and independent eye meshes.
bpy.context.window.scene=newscene
newscene.render.engine='CYCLES';newscene.cycles.samples=24;newscene.cycles.use_denoising=False;newscene.render.resolution_x=560;newscene.render.resolution_y=640;newscene.render.resolution_percentage=100
newscene.world=bpy.data.worlds.new('Neutral world');newscene.world.use_nodes=True;newscene.world.node_tree.nodes['Background'].inputs[0].default_value=(.075,.075,.075,1);newscene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
newscene.view_settings.view_transform='AgX'
def light(name,loc,target,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);newscene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Neutral key',(-.55,-.7,.65),(0,0,0),42,.65);light('Neutral fill',(.55,-.65,.15),(0,0,0),18,.8);light('Soft rim',(.4,.55,.5),(0,0,0),20,.5)
d=bpy.data.cameras.new('Common anatomical camera');c=bpy.data.objects.new(d.name,d);newscene.collection.objects.link(c);newscene.camera=c;d.type='ORTHO';d.ortho_scale=.29
# Save independent candidates in their own collection layers with all source
# materials cleared. The original downloaded file remains immutable.
for idx,(label,_,_) in enumerate(specs):
 for i,group in enumerate(groups):
  for o in group:o.hide_render=i!=idx;o.hide_viewport=i!=idx
 for name,loc in [('front',(0,-1.3,-.022)),('three-quarter',(-.92,-.92,-.022)),('profile',(-1.3,0,-.022))]:
  c.location=loc;c.rotation_euler=(Vector((0,0,-.022))-c.location).to_track_quat('-Z','Y').to_euler()
  newscene.render.filepath=str(R/f'{label}-{name}.png');bpy.ops.render.render(write_still=True)
(R/'neutral-head-base-proof.json').write_text(json.dumps({'source_bundle_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'license_source':'https://www.blender.org/download/demo-files/; Blender Studio Human Base Meshes v1.4.1 CC0','same_orthographic_view_height_m':.29,'source_unfitted_no_old_face_mesh_or_morphs':True,'candidates':proof},indent=2))
# Save a clean independently constructed preview .blend; the external official
# full asset source stays local. Remove unneeded original source scenes and data.
for sc in list(bpy.data.scenes):
 if sc!=newscene:bpy.data.scenes.remove(sc)
for o in list(bpy.data.objects):
 if o.name not in newscene.objects:bpy.data.objects.remove(o,do_unlink=True)
for group in groups:
 for o in group:o.hide_render=False;o.hide_viewport=False
bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'neutral-head-base-comparison.blend'),compress=True)
