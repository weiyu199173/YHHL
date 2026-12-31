import bpy,hashlib,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v212.blend'))
mat=bpy.data.materials['CC0 skin – native UV'];nt=mat.node_tree;n=nt.nodes;l=nt.links;b=n['Principled BSDF'];assert b.inputs['Normal'].is_linked and b.inputs['Roughness'].is_linked
old_normal=b.inputs['Normal'].links[0].from_socket;old_rough=b.inputs['Roughness'].links[0].from_socket
before={'subsurface_weight':float(b.inputs['Subsurface Weight'].default_value),'subsurface_scale':float(b.inputs['Subsurface Scale'].default_value),'specular_ior':float(b.inputs['Specular IOR Level'].default_value),'previous_normal_source_node':old_normal.node.name,'previous_roughness_source_node':old_rough.node.name}
# Small physically scaled pores; use actual object-space coordinates in meters.
# Existing original CC0 atlas, color masks, veins, fine surface normal and suit
# material are preserved. Add a reversible layer to the real skin shader only.
def node(t,name,x,y):
 a=n.new(t);a.name=name;a.label=name;a.location=(x,y);return a
tex=node('ShaderNodeTexCoord','V213 local metric skin coordinates',-950,-1200)
vor=node('ShaderNodeTexVoronoi','V213 discrete pore centers (~0.37mm)',-700,-1200)
vor.voronoi_dimensions='3D';vor.feature='F1';vor.distance='EUCLIDEAN';vor.inputs['Scale'].default_value=2700;vor.inputs['Randomness'].default_value=.92;l.new(tex.outputs['Object'],vor.inputs['Vector'])
pore=node('ShaderNodeMapRange','V213 soft pore depression profile',-450,-1200);pore.clamp=True;pore.interpolation_type='SMOOTHERSTEP';pore.inputs['From Min'].default_value=.06;pore.inputs['From Max'].default_value=.34;pore.inputs['To Min'].default_value=.02;pore.inputs['To Max'].default_value=1;l.new(vor.outputs['Distance'],pore.inputs['Value'])
bump=node('ShaderNodeBump','V213 shallow metric pores on existing native normals',-180,-1200);bump.inputs['Strength'].default_value=.20;bump.inputs['Distance'].default_value=.000075;l.new(old_normal,bump.inputs['Normal']);l.new(pore.outputs['Result'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
noise=node('ShaderNodeTexNoise','V213 local sebum roughness variation (~1.9mm)',-700,-1510);noise.inputs['Scale'].default_value=520;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.55;l.new(tex.outputs['Object'],noise.inputs['Vector'])
rr=node('ShaderNodeMapRange','V213 subtle roughness variation only',-450,-1510);rr.clamp=True;rr.inputs['From Min'].default_value=0;rr.inputs['From Max'].default_value=1;rr.inputs['To Min'].default_value=-.037;rr.inputs['To Max'].default_value=.037;l.new(noise.outputs['Fac'],rr.inputs['Value'])
add=node('ShaderNodeMath','V213 preserve existing skin roughness masks',-180,-1510);add.operation='ADD';l.new(old_rough,add.inputs[0]);l.new(rr.outputs['Result'],add.inputs[1])
cl=node('ShaderNodeClamp','V213 physically bounded skin roughness',40,-1510);cl.inputs['Min'].default_value=.31;cl.inputs['Max'].default_value=.72;l.new(add.outputs[0],cl.inputs['Value']);l.new(cl.outputs['Result'],b.inputs['Roughness'])
b.inputs['Subsurface Weight'].default_value=.16;b.inputs['Subsurface Scale'].default_value=.0032;b.inputs['Specular IOR Level'].default_value=.31
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
info={'source':'V212','actual_skin_material':mat.name,'previous':before,'new_subsurface_weight':.16,'new_subsurface_scale_m':.0032,'new_specular_ior_level':.31,'new_pore_voronoi_scale_per_m':2700,'new_pore_bump_strength':.20,'new_pore_bump_distance_m':.000075,'new_local_roughness_scale_per_m':520,'new_roughness_variation':[-.037,.037],'new_nodes_count':8,'actual_packed_images_sha256':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'body_morph_count':len(bpy.data.objects['Continuous organic body and flexible suit'].data.shape_keys.key_blocks)-1,'draft_not_accepted':True}
assert info['body_morph_count']==34
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v213.blend'),compress=True)
(R/'skin-microstructure-study-v213.json').write_text(json.dumps(info,indent=2))
