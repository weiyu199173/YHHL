"""Physically separated lacquered flexible red polymer and black textile on existing native suit colors."""
import bpy,math,json,statistics as st
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v252.blend'));body=bpy.data.objects['Continuous organic body and flexible suit'];m=body.data
old=m.materials[0];old.use_fake_user=True;ma=old.copy();ma.name='V253 deep cherry technical polymer and matte textile';m.materials[0]=ma
t=ma.node_tree;n=t.nodes;l=t.links;p=n['Principled BSDF'];attrs=m.color_attributes['CostumeColor'];ids={i for q in m.polygons if q.material_index==0 for i in q.vertices}
reds=[attrs.data[i].color[0]for i in ids]
def new(ty,name):
 q=n.new(ty);q.name=name;q.label=name;q.location=(850+240*(len(n)%5),-700-160*(len(n)//5));return q
def op(typ,a,b,name):
 q=new('ShaderNodeMath',name);q.operation=typ
 for i,v in enumerate((a,b)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def mapr(src,lo,hi,a,b,name):
 q=new('ShaderNodeMapRange',name);q.clamp=True;q.inputs['From Min'].default_value=lo;q.inputs['From Max'].default_value=hi;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;l.new(src,q.inputs['Value']);return q.outputs['Result']
def tint(src,fac,rgb,name):
 q=new('ShaderNodeMixRGB',name);q.blend_type='MULTIPLY';l.new(src,q.inputs['Color1']);l.new(fac,q.inputs['Fac']);q.inputs['Color2'].default_value=(*rgb,1);return q.outputs['Color']
src=n['Color Attribute'].outputs['Color'];red=n['Separate Color'].outputs['Red']
# Native vertex colors define black seam versus red flexible panel, without adding a painted texture.
mask=mapr(red,.055,.24,0,1,'V253 native red polymer coverage')
base=tint(src,mask,(.80,.76,.73),'V253 deeper cherry panel pigment');l.new(base,p.inputs['Base Color'])
# Red polymer has a distinct, bounded clearcoat; black fabric stays diffuse and matte.
l.new(mapr(mask,0,1,.005,.045,'V253 nonmetal flexible materials'),p.inputs['Metallic'])
l.new(mapr(mask,0,1,.045,.33,'V253 lacquer coat versus textile'),p.inputs['Coat Weight'])
l.new(mapr(mask,0,1,.46,.245,'V253 independent clearcoat roughness'),p.inputs['Coat Roughness'])
l.new(mapr(mask,0,1,.22,.0,'V253 black textile microfiber sheen'),p.inputs['Sheen Weight']);p.inputs['Sheen Roughness'].default_value=.5
p.inputs['IOR'].default_value=1.47;p.inputs['Specular IOR Level'].default_value=.48
rough=mapr(mask,0,1,.565,.32,'V253 dry textile to flexible polymer roughness')
grain=n['Noise Texture'].outputs['Fac'];shift=mapr(grain,0,1,-.035,.035,'V253 metric local roughness grain')
q=new('ShaderNodeClamp','V253 bounded actual roughness');q.inputs['Min'].default_value=.265;q.inputs['Max'].default_value=.65;l.new(op('ADD',rough,shift,'V253 region plus local roughness'),q.inputs['Value']);l.new(q.outputs[0],p.inputs['Roughness'])
# Consolidate the existing two native grain nodes, no new nested bump; separate black/paint relief.
anis=n['Noise Texture.001'].outputs['Fac'];height=op('ADD',op('MULTIPLY',grain,.65,'V253 isotropic micrograin'),op('MULTIPLY',anis,.35,'V253 directional polymer grain'),'V253 combined native height')
bump=n['Bump'];bump.inputs['Distance'].default_value=.00016;l.new(height,bump.inputs['Height']);l.new(mapr(mask,0,1,.30,.17,'V253 textile versus polymer relief'),bump.inputs['Strength']);l.new(bump.outputs['Normal'],p.inputs['Normal']);l.new(bump.outputs['Normal'],p.inputs['Coat Normal'])
n.remove(n['Bump.001'])
def maskv(q):return min(1,max(0,(q-.055)/(.24-.055)))
masks=[maskv(v)for v in reds];res={'source':'V252','candidate':'V253','old_suit_material_archived':old.name,'new_material':ma.name,'native_suit_vertices':len(ids),'native_red_color_range':[min(reds),st.median(reds),max(reds)],'red_polymer_mask_positive_vertices':sum(x>.001 for x in masks),'red_polymer_mask_full_vertices':sum(x>.999 for x in masks),'blackish_vertices':sum(x<.001 for x in masks),'actual_material_nodes':len(n),'native_texture_color_attribute_unchanged':True,'actual_mapped_base_multiplier':[.80,.76,.73],'red_polymer_roughness_center':.32,'black_textile_roughness_center':.565,'coating_weight_range':[.045,.33],'coating_roughness_range':[.245,.46],'combined_metric_relief_distance_m':.00016,'geometry_unchanged':True,'scope':'authored physical shader response, not measured material sample or final atlas'}
(R/'technical-suit-study-v253.json').write_text(json.dumps(res,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v253.blend'),compress=True);print(res)
