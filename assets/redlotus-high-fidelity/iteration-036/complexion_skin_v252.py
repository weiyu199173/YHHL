"""Separate diffuse complexion experiment; native UV texture, lip color and original skin graph retained."""
import bpy,math,json,statistics as st
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v251.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
old=m.materials[1];old.use_fake_user=True;ma=old.copy();ma.name='V252 skin • warm capillary and pigment strata';m.materials[1]=ma
n=ma.node_tree.nodes;l=ma.node_tree.links;p=n['Principled BSDF'];ids={i for f in m.polygons if f.material_index==1 for i in f.vertices}
attr=m.color_attributes.new(name='V252 face complexion distribution',type='FLOAT_COLOR',domain='POINT');zones=m.color_attributes['V251 native face optical zones'];lipattr=m.color_attributes['MakeupMasksV11'];vals=[]
def clamp(x):return min(1,max(0,x))
def g(x,z,cx,cz,sx,sz):return math.exp(-.5*((x-cx)/sx)**2-.5*((z-cz)/sz)**2)
for i in range(len(m.vertices)):
 if i not in ids:attr.data[i].color=(0,0,0,0);continue
 co=ks[0].data[i].co.copy()
 for k in ks[1:]:
  if k.value:co+=(k.data[i].co-k.relative_key.data[i].co)*k.value
 x,y,z=o.matrix_world@co;ax=abs(x);q=zones.data[i].color;cov=q[3]
 # Broad but nonuniform complexion from modeled anatomy; never imported reference pixels.
 malar=g(ax,z,.046,.125,.022,.024);temple=g(ax,z,.066,.182,.018,.034);jaw=g(ax,z,.048,.086,.022,.020)
 warm=clamp(.30+.20*malar+.29*temple+.19*jaw)
 vessel=clamp(q[2]*(.86+.14*g(ax,z,.034,.134,.023,.027)))
 protect=clamp(lipattr.data[i].color[1]);attr.data[i].color=(warm,vessel,protect,cov)
 if cov>.05:vals.append((warm,vessel,cov))
def new(ty,name):
 q=n.new(ty);q.name=name;q.label=name;q.location=(2800+250*(len(n)%4),-1200-140*(len(n)//5));return q
def op(typ,a,b,name):
 q=new('ShaderNodeMath',name);q.operation=typ
 for i,v in enumerate((a,b)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def blend(fac,a,b,name):return op('ADD',op('MULTIPLY',a,op('SUBTRACT',1,fac,name+' complement'),name+' base'),op('MULTIPLY',b,fac,name+' alt'),name)
def mul_color(source,fac,mult,name):
 q=new('ShaderNodeMixRGB',name);q.blend_type='MULTIPLY';l.new(source,q.inputs[1])
 if isinstance(fac,(float,int)):q.inputs[0].default_value=fac
 else:l.new(fac,q.inputs[0])
 if isinstance(mult,tuple):q.inputs[2].default_value=mult
 else:l.new(mult,q.inputs[2])
 return q.outputs[0]
def map_scalar(src,a,b,name):
 q=new('ShaderNodeMapRange',name);q.clamp=True;q.inputs['From Min'].default_value=0;q.inputs['From Max'].default_value=1;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;l.new(src,q.inputs['Value']);return q.outputs['Result']
vc=new('ShaderNodeVertexColor','V252 anatomically local complexion');vc.layer_name=attr.name;se=new('ShaderNodeSeparateColor','V252 pigment vascular separation');l.new(vc.outputs['Color'],se.inputs['Color'])
r=se.outputs['Red'];v=se.outputs['Green'];cov=vc.outputs['Alpha']
# Existing strong blush layer uses the source texture and artistic mask; preserve its original factor outside face.
blush=n['Mix (Legacy).001'];orig=blush.inputs[0].links[0].from_socket
blush_factor=blend(cov,orig,op('MULTIPLY',orig,.72,'V252 attenuate older opaque cheek blush'),'V252 blend old blush with lighter local response');l.new(blush_factor,blush.inputs[0])
# Consolidate the fine relief with the existing metric pore height. Avoid an extra nested Bump
# evaluating the entire prior normal graph repeatedly; actual detail remains as bounded micro-height.
pore=n['V213 shallow metric pores on existing native normals'];oldheight=pore.inputs['Height'].links[0].from_socket
fine=n['V251 fine epidermal network ~0.18mm'];micro=op('MULTIPLY',op('SUBTRACT',fine.outputs['Fac'],.5,'V252 centered fine relief'),op('MULTIPLY',cov,.15,'V252 fine height mask'),'V252 local fine relief height')
height=op('ADD',oldheight,micro,'V252 consolidated pore and fine microheight');l.new(height,pore.inputs['Height'])
l.new(pore.outputs['Normal'],n['V216 lip microgeometry on original normals'].inputs['Normal'])
n.remove(n['V251 restrained epidermal micro-normal'])
# A bounded diffuse melanin/pigment tint, not a baked shadow, applied after existing UV and makeup layers.
src=p.inputs['Base Color'].links[0].from_socket
strength=op('MULTIPLY',cov,map_scalar(r,.55,.88,'V252 pigment amount variation'),'V252 pigment coverage')
base=mul_color(src,strength,(.90,.82,.78,1),'V252 restrained warm natural complexion')
coord=n['V213 local metric skin coordinates'];noise=new('ShaderNodeTexNoise','V252 capillary mottling ~3.7mm');noise.inputs['Scale'].default_value=270;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.66;l.new(coord.outputs['Object'],noise.inputs['Vector'])
ramp=new('ShaderNodeValToRGB','V252 bounded vascular chroma variation')
ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=(.95,.935,.95,1)
ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(1.03,1.012,1.006,1);l.new(noise.outputs['Fac'],ramp.inputs['Fac'])
amount=op('MULTIPLY',cov,map_scalar(v,.12,.55,'V252 local vessel visibility'),'V252 region-modulated vascular variation')
out=mul_color(base,amount,ramp.outputs['Color'],'V252 actual shallow capillary color variation');l.new(out,p.inputs['Base Color'])
res={'source':'V251','candidate':'V252','original_V251_material_archived':old.name,'attribute':attr.name,'actual_coverage_vertices':len(vals),'mask_distribution':{'warm':[min(a for a,b,c in vals),st.median(a for a,b,c in vals),max(a for a,b,c in vals)],'vessels':[min(b for a,b,c in vals),st.median(b for a,b,c in vals),max(b for a,b,c in vals)]},'candidate_material':ma.name,'actual_shader_nodes':len(n),'old_blush_local_factor':.72,'diffuse_local_multiplier':[.90,.82,.78],'pigment_strength_range':[.55,.88],'micro_vascular_spatial_scale_m':1/270,'vascular_multiplier_min':[.95,.935,.95],'max':[1.03,1.012,1.006],'all_old_UV_and_masks_preserved':True,'geometry_unchanged':True,'actual_fine_relief_consolidated_into_original_pore_height':True,'fine_height_amplitude':.15,'scope':'artistic physiological proxy; not calibrated skin spectroscopy'}
(R/'complexion-study-v252.json').write_text(json.dumps(res,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v252.blend'),compress=True);print(res)
