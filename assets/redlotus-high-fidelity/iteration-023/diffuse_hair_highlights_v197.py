import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v196.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
# V196 real rear detail proves root tip is integrated, but several core locks and the
# new small root ridges have too concentrated artificial specular streaks. Restore
# a softer organic optical highlight on the actual existing strand/core shaders.
stats=[]
for m in bpy.data.materials:
 if not m.name.startswith(('V194 deep auburn sculpted gathered root transition','V194 individual root fiber tint ','V165 dark burgundy surface tress core','V165 actual natural auburn fiber tint ')):continue
 if not m.use_nodes:continue
 b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 keys=['Roughness','Specular IOR Level','Coat Weight','Anisotropic']
 old={k:float(b.inputs[k].default_value) for k in keys}
 core=('core' in m.name or 'transition' in m.name)
 if core:
  b.inputs['Roughness'].default_value=.465;b.inputs['Specular IOR Level'].default_value=.30;b.inputs['Coat Weight'].default_value=.025;b.inputs['Anisotropic'].default_value=.70
 else:
  b.inputs['Roughness'].default_value=max(.405,old['Roughness']);b.inputs['Specular IOR Level'].default_value=.31;b.inputs['Coat Weight'].default_value=.018;b.inputs['Anisotropic'].default_value=.74
 owners=[o.name for o in col.all_objects if not o.hide_render and o.type in ('MESH','CURVE') and any(x==m for x in o.data.materials)]
 assert owners
 stats.append({'actual_material':m.name,'actual_visible_owners':len(owners),'before':old,'after':{k:float(b.inputs[k].default_value) for k in keys}})
assert len(stats)==9 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v197-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v197.blend'),compress=True)
(R/'diffuse-hair-highlights-study-v197.json').write_text(json.dumps({'actual_existing_root_and_rear_hair_shaders':stats,'all_actual_geometry_and_colors_preserved':True,'draft_not_accepted':True},indent=2))
