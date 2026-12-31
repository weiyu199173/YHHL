"""Edit the actual ray-hit visible outer suit shell (not covered base body).
Reversible material copy, native vertex colors/geometry preserved, no new images.
"""
import bpy,math,json,statistics as st,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v254.blend'))
hits=json.loads((R/'visible-suit-hit-study-v254.json').read_text())
objname='V38 dense anatomical sculpted flexible suit shell';matname='V38 fine leather fabric with sculpted folds'
assert sum(x.get('actual_hit_object')==objname and x.get('actual_material')==matname for x in hits.values())>=6
o=bpy.data.objects[objname];me=o.data;slot=next(i for i,m in enumerate(me.materials)if m.name==matname)
old=me.materials[slot];old.use_fake_user=True;ma=old.copy();ma.name='V255 visible outer cherry lacquer and dry textile';me.materials[slot]=ma
t=ma.node_tree;n=t.nodes;l=t.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
def val(v):
 if hasattr(v,'__len__') and not isinstance(v,str):return list(v)
 return v if isinstance(v,(int,float,str,bool)) else str(v)
def socket_info(s):
 try:v=val(s.default_value)
 except:v=None
 return {'name':s.name,'value':v,'linked':bool(s.is_linked),'source':s.links[0].from_node.name if s.is_linked else None}
old_graph={'name':old.name,'node_count':len(old.node_tree.nodes),'nodes':[{'name':x.name,'type':x.bl_idname,'inputs':[socket_info(s)for s in x.inputs],'layer_name':getattr(x,'layer_name',None)}for x in old.node_tree.nodes],'links':[(q.from_node.name,q.from_socket.name,q.to_node.name,q.to_socket.name)for q in old.node_tree.links]}
(R/'visible-suit-original-graph-v255.json').write_text(json.dumps(old_graph,indent=2))
orig={k:socket_info(p.inputs[k])for k in ('Base Color','Roughness','Metallic','Coat Weight','Coat Roughness','Specular IOR Level','Normal')}
def new(ty,name):
 q=n.new(ty);q.name=name;q.label=name;q.location=(1400+260*(len(n)%5),-650-170*(len(n)//5));return q
def op(typ,a,b,name):
 q=new('ShaderNodeMath',name);q.operation=typ
 for i,v in enumerate((a,b)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def mapr(src,lo,hi,a,b,name):
 q=new('ShaderNodeMapRange',name);q.clamp=True;q.inputs['From Min'].default_value=lo;q.inputs['From Max'].default_value=hi;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;l.new(src,q.inputs['Value']);return q.outputs['Result']
def mix_scalar(fac,a,b,name):
 q=new('ShaderNodeMix',name);q.data_type='FLOAT';q.clamp_factor=True
 l.new(fac,q.inputs[0])
 for i,v in ((2,a),(3,b)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def inp_source(s):
 if s.is_linked:return s.links[0].from_socket
 return float(s.default_value)
base=p.inputs['Base Color']
if base.is_linked:src=base.links[0].from_socket
else:
 q=new('ShaderNodeRGB','V255 original constant base');q.outputs[0].default_value=base.default_value;src=q.outputs[0]
# Use the actual output of the visible shell color graph. Dark textiles/hardware are protected.
sep=new('ShaderNodeSeparateColor','V255 actual shell red chroma');l.new(src,sep.inputs['Color'])
red=sep.outputs['Red'];green=sep.outputs['Green'];blue=sep.outputs['Blue']
dom=op('SUBTRACT',red,op('MAXIMUM',green,blue,'V255 green-blue floor'),'V255 red dominance')
mask=mapr(dom,.025,.14,0.,1.,'V255 red shell-only response')
q=new('ShaderNodeMixRGB','V255 deeper ruby selective albedo');q.blend_type='MULTIPLY';l.new(mask,q.inputs['Fac']);l.new(src,q.inputs['Color1']);q.inputs['Color2'].default_value=(.71,.61,.66,1);l.new(q.outputs[0],base)
# Physically varying local roughness using authored metric noise; existing normal/geometry unchanged.
coord=new('ShaderNodeTexCoord','V255 metric shell coordinates');noise=new('ShaderNodeTexNoise','V255 fine local roughness variation ~2mm');noise.inputs['Scale'].default_value=500;noise.inputs['Detail'].default_value=2.0;noise.inputs['Roughness'].default_value=.62;l.new(coord.outputs['Object'],noise.inputs['Vector'])
rough=mapr(noise.outputs['Fac'],0,1,.30,.42,'V255 lacquer roughness bounded')
for k,v,name in [('Roughness',rough,'roughness'),('Metallic',.025,'dielectric polymer'),('Coat Weight',.21,'clear lacquer coating'),('Coat Roughness',.27,'coat roughness'),('Specular IOR Level',.40,'specular level')]:
 s=p.inputs[k];oldsrc=inp_source(s);l.new(mix_scalar(mask,oldsrc,v,'V255 local red '+name),s)
# Old exact geometry, UVs, node inputs retained in archived original material. Only this actual shell slot changed.
res={'source':'V254','candidate':'V255','actual_ray_hit_shell':objname,'actual_ray_hit_material':matname,'actual_hit_count':sum(x.get('actual_hit_object')==objname for x in hits.values()),'actual_ray_samples':len(hits),'target_slot':slot,'native_shell_vertices':len(me.vertices),'native_shell_faces':len(me.polygons),'native_shell_uv_layers':[x.name for x in me.uv_layers],'native_shell_color_attrs':[(x.name,x.domain,x.data_type,len(x.data))for x in me.color_attributes],'archived_original_material':old.name,'candidate_material':ma.name,'old_principled':orig,'actual_new_shader_nodes':len(n),'actual_red_chroma_mask_thresholds':[.025,.14],'red_albedo_multiply':[.71,.61,.66],'red_roughness_bounds':[.30,.42],'red_coat_weight':.21,'red_coat_roughness':.27,'red_metallic':.025,'red_specular':.40,'old_normal_chain_untouched':True,'actual_only_target_slot_edited':True,'geometry_unchanged':True,'scope':'authored visual response on actual visible shell, not calibrated material measurement or final PBR'}
(R/'visible-suit-study-v255.json').write_text(json.dumps(res,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v255.blend'),compress=True);print(res)
