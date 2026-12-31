import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v189.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# Source rear hair has dark wine-brown underlying volume and more coherent narrow
# flowing highlights rather than many equally bright isolated glints. Preserve real
# separate core/fibers. Adjust only true V165 outer sweeping rear locks' existing shaders,
# never source image or an artificial painted hair overlay.
stats=[]
names=('V165 dark burgundy surface tress core','V165 actual natural auburn fiber tint ')
for m in bpy.data.materials:
 if not any(m.name.startswith(k) for k in names):continue
 assert m.use_nodes
 b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 def v(k):return float(b.inputs[k].default_value)
 prev={k:v(k) for k in ['Roughness','Specular IOR Level','Coat Weight','Anisotropic']}
 if m.name.startswith(names[0]):
  b.inputs['Roughness'].default_value=.355;b.inputs['Specular IOR Level'].default_value=.45;b.inputs['Coat Weight'].default_value=.10;b.inputs['Anisotropic'].default_value=.82
 else:
  b.inputs['Roughness'].default_value=max(.30,prev['Roughness']-.035);b.inputs['Specular IOR Level'].default_value=.39;b.inputs['Coat Weight'].default_value=.045;b.inputs['Anisotropic'].default_value=.81
 after={k:v(k) for k in prev}
 owners=[o.name for o in col.all_objects if not o.hide_render and o.type in ('MESH','CURVE') and any(x==m for x in o.data.materials)]
 assert owners
 stats.append({'actual_material':m.name,'actual_visible_owner_count':len(owners),'before':prev,'after':after})
assert len(stats)==5 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v190-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v190.blend'),compress=True)
(R/'rear-hair-finish-study-v190.json').write_text(json.dumps({'actual_existing_rear_hair_shaders':stats,'all_actual_geometry_unchanged':True,'no_source_pixels':True,'draft_not_accepted':True},indent=2))
