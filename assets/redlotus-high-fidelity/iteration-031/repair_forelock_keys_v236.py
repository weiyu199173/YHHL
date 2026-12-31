import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();original=json.loads((R/'original-forelock-bases-v232.json').read_text());hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
dg=bpy.context.evaluated_depsgraph_get();records=[]
for name,coords in original.items():
 o=bpy.data.objects[name];k=o.data.shape_keys.key_blocks;assert len(k)==1 and k[0].name=='V233 feathered distal taper',(o.name,len(k))
 # Blender created a single Basis when the old script called shape_key_add on keyless meshes.
 # Preserve the actual evaluated groom, restore the real mesh basis from V232,
 # then create a true additional morph key; verify evaluated vertex identity.
 ev=o.evaluated_get(dg);mesh=ev.to_mesh();actual=[v.co.copy() for v in mesh.vertices];ev.to_mesh_clear();assert len(coords)==len(actual)==len(o.data.vertices)
 o.shape_key_clear()
 for v,p in zip(o.data.vertices,coords):v.co=p
 o.shape_key_add(name='Basis',from_mix=False)
 key=o.shape_key_add(name='V233 feathered distal taper',from_mix=False)
 for v,p in zip(key.data,actual):v.co=p
 key.value=1.
 bpy.context.view_layer.update()
 mb=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();err=max((v.co-p).length for v,p in zip(mb.vertices,actual));o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
 assert err<1e-6,(name,err)
 records.append({'object':name,'true_additional_morph_keys':len(o.data.shape_keys.key_blocks)-1,'actual_repaired_basis_points':len(coords),'evaluated_geometry_max_error_m':err,'actual_max_key_displacement_m':max((Vector(p)-a).length for p,a in zip(coords,actual))})
info={'parent':'V235','reason':'single shape-key was actually Basis; repair reversible morph keys without changing evaluated hair sculpt','actual_repaired_core_meshes':len(records),'actual_true_reversible_keys':sum(x['true_additional_morph_keys'] for x in records),'actual_evaluated_geometry_max_error_m':max(x['evaluated_geometry_max_error_m'] for x in records),'records':records,'packed_original_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v236.blend'),compress=True);(R/'forelock-key-repair-study-v236.json').write_text(json.dumps(info,indent=2));print(info)
