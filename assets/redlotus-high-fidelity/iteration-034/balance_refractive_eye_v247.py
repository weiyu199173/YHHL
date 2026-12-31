import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();m=bpy.data.materials['V245 independent native cornea • refractive layer'];n=m.node_tree.nodes['V245 controlled thin corneal refraction'];prior=n.inputs[0].default_value;n.inputs[0].default_value=.18;n.name='V247 subdued thin corneal refraction'
iris=bpy.data.materials['V246 native iris radial microstructure']
info={'parent':'V246','prior_refraction_blend':prior,'actual_new_refraction_blend':.18,'actual_iris_material_retained':iris.name,'actual_4_separate_eye_meshes_retained':True,'all_geometry_unchanged':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'not_measured_optical_calibration':True,'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v247.blend'),compress=True);(R/'eye-balance-study-v247.json').write_text(json.dumps(info,indent=2));print(info)
