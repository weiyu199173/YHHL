import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v186.blend'));s=bpy.context.scene;ob=s.objects['V38 dense anatomical sculpted flexible suit shell'];me=ob.data;m=me.materials[0];nt=m.node_tree;b=nt.nodes['Principled BSDF'];col=me.color_attributes['CostumeColor']
# Original source has glossy chest/sleeve highlights and predominantly softer red lower
# trousers/rear fabric. Preserve V186 jacket and elbow details, use actual mesh positions
# to separate cloth finish zones with smooth local blend, not a raster or projection.
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
attr=me.color_attributes.new(name='V187RegionalTextileFinish',type='FLOAT_COLOR',domain='POINT')
col=me.color_attributes['CostumeColor'];attr=me.color_attributes['V187RegionalTextileFinish'];n=0;fmin=1;fmax=0
for v in me.vertices:
 x,y,z=v.co;c=col.data[v.index].color
 red=sm((c[0]-.075)/.10)*sm((c[0]-1.8*c[1])/.08)
 lower=sm((-.37-z)/.14)
 # Rear lower jacket transitions to the softer panel; chest and upper sleeves unchanged.
 rear=sm((y-.015)/.055)*sm((-.10-z)/.17)*.28
 f=max(lower,rear)*red
 attr.data[v.index].color=(f,f,f,1)
 if f>.01:n+=1;fmin=min(fmin,f);fmax=max(fmax,f)
assert n>1000
an=nt.nodes.new('ShaderNodeVertexColor');an.layer_name=attr.name;sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(an.outputs['Color'],sep.inputs['Color'])
def remap(label,to0,to1):
 n=nt.nodes.new('ShaderNodeMapRange');n.label=label;n.inputs['To Min'].default_value=to0;n.inputs['To Max'].default_value=to1;nt.links.new(sep.outputs['Red'],n.inputs['Value']);return n.outputs['Result']
old=b.inputs['Roughness'].links[0].from_socket;mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';nt.links.new(old,mul.inputs[0]);nt.links.new(remap('Lower red panels: softer roughness',1,1.30),mul.inputs[1]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
old=b.inputs['Coat Weight'].links[0].from_socket;mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';nt.links.new(old,mul.inputs[0]);nt.links.new(remap('Lower red panels: restrained coat',1,.46),mul.inputs[1]);nt.links.new(mul.outputs[0],b.inputs['Coat Weight'])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v187-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v187.blend'),compress=True)
(R/'regional-fabric-finish-study-v187.json').write_text(json.dumps({'actual_restraint_zone_vertices':n,'local_mask_min_nonzero':fmin,'local_mask_max':fmax,'roughness_factor_max':1.30,'coat_factor_min':.46,'original_jacket_red_gloss_preserved':True,'no_geometry_change_this_step':True,'draft_not_accepted':True},indent=2))
