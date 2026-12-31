import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v206.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];fc=bpy.data.collections['01 Face, eyes & forehead ornament']
# V206 actual visual trial demonstrated why a broad phenotype macro is inappropriate
# to the already positioned independent eye globes: the eyelid opening moved off the iris.
# Remove that key from all affected independent objects, retain only useful native local
# adult face controls, and explicitly rebalance morphology toward a natural oval face.
stats=json.loads((R/'native-face-morph-fit-study-v206.json').read_text())
bad='Native face • native-asian-phenotype-face-only'
objects=[body]+[o for o in fc.all_objects if o.type in ('MESH','CURVE') and o.data.shape_keys]
removed=[]
for o in objects:
 keys=o.data.shape_keys.key_blocks
 if bad in keys:
  o.shape_key_remove(keys[bad]);removed.append(o.name)
assert body.name in removed and bad not in body.data.shape_keys.key_blocks
weights={}
for t in stats['actual_editable_native_morph_keys']:
 name='Native face • '+t['native_target'].split('/')[-1]
 if name==bad:continue
 weights[name]=min(1,t['requested_weight']*.92)
weights['Native face • soft-jaw-shape']=.63
weights['Native face • chin-height-decr']=.39
weights['Native face • head-oval']=.14
weights['Native face • mouth-angles-up']=.49
weights['Native face • eyebrows-trans-up']=.28
# Leave eye globes in place and keep the shape keys that affect eyelid height and outer corner restrained.
for k in ['l-eye-corner2-up','r-eye-corner2-up']:weights['Native face • '+k]=.27
for k in ['l-eye-height2-decr','r-eye-height2-decr']:weights['Native face • '+k]=.13
keys=body.data.shape_keys.key_blocks;basis=keys[0];sumd=[Vector() for _ in basis.data]
for key in keys[1:]:
 w=weights[key.name]
 for j in range(len(sumd)):sumd[j]+=(key.data[j].co-basis.data[j].co)*w
peak=max(d.length for d in sumd);factor=min(1,.0085/max(peak,1e-8))
for o in objects:
 for key in o.data.shape_keys.key_blocks[1:]:
  key.value=weights[key.name]*factor
assert peak*factor<.010
M=body.matrix_world;assert all(d.length<1e-7 for j,d in enumerate(sumd) if (M@basis.data[j].co).z<.046)
# Real evaluated vertex positions before subdivision, not inferred only from weights.
mods=[(m,m.show_viewport) for m in body.modifiers]
for m,state in mods:m.show_viewport=False
bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();assert len(me.vertices)==len(basis.data)
err=max((v.co-(basis.data[j].co+sumd[j]*factor)).length for j,v in enumerate(me.vertices));ev.to_mesh_clear()
for m,state in mods:m.show_viewport=state
assert err<.000015,err
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v208-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v208.blend'),compress=True)
(R/'native-face-refined-study-v208.json').write_text(json.dumps({'actual_removed_problem_macro_from_objects':removed,'actual_independent_body_morph_keys':len(keys)-1,'actual_normalized_weights':{k:v*factor for k,v in weights.items()},'actual_combined_max_displacement_mm':peak*factor*1000,'actual_evaluated_mesh_base_error_mm':err*1000,'actual_original_eye_globes_and_base_mesh_preserved':True,'draft_not_accepted':True},indent=2))
