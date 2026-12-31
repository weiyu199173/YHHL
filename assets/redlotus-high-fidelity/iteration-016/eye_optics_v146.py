import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v145r.blend'));s=bpy.context.scene;eye=s.objects['Separate organic eyes'];body=s.objects['Continuous organic body and flexible suit']
m=eye.data.materials[0];nt=m.node_tree;b=nt.nodes.get('Principled BSDF');assert b is not None and b.inputs['Base Color'].is_linked
# The existing licensed native eye atlas and UV centers were inspected during V88; local iris-only color
# and roughness response, preserving the scleral region and organic globes. No new texture or projected source.
tc=nt.nodes.new('ShaderNodeTexCoord');ds=[]
for x,y in ((724/1024,1-305/1024),(299/1024,1-727/1024)):
 n=nt.nodes.new('ShaderNodeVectorMath');n.operation='DISTANCE';nt.links.new(tc.outputs['UV'],n.inputs[0]);n.inputs[1].default_value=(x,y,0);ds.append(n.outputs['Value'])
mn=nt.nodes.new('ShaderNodeMath');mn.operation='MINIMUM';nt.links.new(ds[0],mn.inputs[0]);nt.links.new(ds[1],mn.inputs[1])
mask=nt.nodes.new('ShaderNodeMapRange');mask.label='V146 local iris response, licensed atlas';mask.interpolation_type='SMOOTHSTEP';mask.clamp=True;mask.inputs['From Min'].default_value=.105;mask.inputs['From Max'].default_value=.170;mask.inputs['To Min'].default_value=1;mask.inputs['To Max'].default_value=0;nt.links.new(mn.outputs[0],mask.inputs['Value'])
orig=b.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[2].default_value=(.74,.84,.93,1);nt.links.new(mask.outputs['Result'],mix.inputs[0]);nt.links.new(orig,mix.inputs[1]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['From Min'].default_value=0;rough.inputs['From Max'].default_value=1;rough.inputs['To Min'].default_value=.31;rough.inputs['To Max'].default_value=.19;nt.links.new(mask.outputs['Result'],rough.inputs['Value']);nt.links.new(rough.outputs['Result'],b.inputs['Roughness'])
# Physical clear-coat film represents the tear/corneal sheen on the existing real eye surface, not image compositing.
b.inputs['Coat Weight'].default_value=.27;b.inputs['Coat Roughness'].default_value=.105;b.inputs['Coat IOR'].default_value=1.376;b.inputs['IOR'].default_value=1.39;b.inputs['Specular IOR Level'].default_value=.34
# Soften only localized dark eyeliner on the actual existing vertex pigment field; preserve all geometry.
a=body.data.color_attributes['MakeupMasksV11'];n=0
def G(x,c,w):return math.exp(-((x-c)/w)**2)
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if y>-.028 or not .138<z<.187 or not .014<X<.07:continue
 c=list(a.data[v.index].color)
 # outer corner and lower lid source are less black than current angular makeup.
 w=G(z,.157,.012)*G(X,.043,.021);w2=.48*G(z,.175,.010)*G(X,.055,.012)
 if c[2]>.03 and w+w2>.04:c[2]*=1-.18*min(1,w+w2);a.data[v.index].color=c;n+=1
assert n>100 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v146-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v146.blend'),compress=True)
(R/'eye-optics-study-v146.json').write_text(json.dumps({'native_licensed_atlas_preserved':True,'actual_iris_uv_center_mask':[[724/1024,1-305/1024],[299/1024,1-727/1024]],'iris_only_tint_multiplier':[.74,.84,.93],'actual_roughness_iris_sclera':[.19,.31],'physical_coat_weight':.27,'actual_skin_pigment_vertices_adjusted':n,'original_eye_meshes_preserved':True,'draft_not_accepted':True},indent=2))
