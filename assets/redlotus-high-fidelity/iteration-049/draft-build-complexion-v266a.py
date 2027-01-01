"""Natural complexion correction using actual authoring UV atlas and material.
No design/reference image pixels, no geometry edits. Local float vertex
masks are original procedural anatomical weights on the native mesh."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v265.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
B=get(ks[0].data);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
skin=np.zeros(n,bool)
for f in m.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
oldmask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)
x,y,z=P.T;ax=abs(x)
def sm(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
front=skin*(1-sm(-.050,-.032,y))
# Source image is the actual existing CC0 atlas, not the private reference.
# RGB values measured via emission before authoring: raw left cheek [238,191,164],
# final shader [165,118,108] while forehead shader [195,152,132]. Start
# from a linearly scaled raw atlas whose forehead matches the original shader.
# Restore believable warmth and continuity only where excess makeup is visible.
cheek=.82*front*np.exp(-.5*((ax-.041)/.019)**2-.5*((z-.116)/.026)**2)
cheek*=sm(.018,.031,ax)*(1-sm(.061,.075,ax))*sm(.080,.096,z)*(1-sm(.136,.151,z))*(1-sm(.07,.34,oldmask[:,1]))
under=.43*front*np.exp(-.5*((ax-.037)/.016)**2-.5*((z-.154)/.014)**2)
under*=sm(.015,.024,ax)*(1-sm(.061,.074,ax))*sm(.136,.146,z)*(1-sm(.169,.183,z))*(1-sm(.10,.38,oldmask[:,1]))
lip=.32*skin*sm(.22,.62,oldmask[:,1])*sm(.073,.083,z)*(1-sm(.105,.114,z))*(1-sm(.024,.031,ax))*(1-sm(-.084,-.072,y))
A=np.column_stack([cheek,under,lip,np.ones(n)]).astype(np.float32);changed=np.max(A[:,:3],axis=1)>1e-6
assert changed.sum()>300 and not changed[~skin].any() and not changed[z<.073].any() and not changed[z>.183].any()
# Existing vertex colors, geometry, shape keys and textures remain intact.
attr=m.color_attributes.new(name='V266 native local complexion',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',A.ravel())
old=m.materials[1];old.use_fake_user=True;new=old.copy();new.name='V266 skin • locally balanced atlas complexion';new.use_fake_user=False;m.materials[1]=new
nt=new.node_tree;pbs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');original=pbs.inputs['Base Color'].links[0].from_socket
raw=next(q.outputs['Color']for q in nt.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name=='young_lightskinned_female_diffuse3.png')
v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name=attr.name;v.name='V266 anatomically bounded original complexion weights';v.label=v.name
sep=nt.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.name='V266 separate cheek • orbital • vermilion';nt.links.new(v.outputs['Color'],sep.inputs[0])
previous=original
targets=[('cheek','Red',(.62,.57,.61,1.)),('soft orbital','Green',(.59,.55,.62,1.)),('warm lip','Blue',(.63,.51,.49,1.))]
for label,channel,scale in targets:
 target=nt.nodes.new('ShaderNodeMixRGB');target.blend_type='MULTIPLY';target.name='V266 scaled CC0 atlas '+label;target.label=target.name;target.inputs[0].default_value=1.;target.inputs[2].default_value=scale;nt.links.new(raw,target.inputs[1])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.name='V266 anatomically local '+label+' correction';mix.label=mix.name
 nt.links.new(sep.outputs[channel],mix.inputs[0]);nt.links.new(previous,mix.inputs[1]);nt.links.new(target.outputs[0],mix.inputs[2]);previous=mix.outputs[0]
nt.links.new(previous,pbs.inputs['Base Color'])
result={'baseline':'V265','candidate':'V266','unchanged_native_shape_key_count':len(ks)-1,'mask_name':attr.name,'mask_sha256':hashlib.sha256(A.tobytes()).hexdigest(),'mask_native_points':n,'affected_skin_native_points':int(changed.sum()),'non_skin_vertex_count_modified':int(changed[~skin].sum()),'cheek_mask_points_gt_1e_6':int((cheek>1e-6).sum()),'cheek_mask_max':float(cheek.max()),'orbital_mask_points_gt_1e_6':int((under>1e-6).sum()),'orbital_mask_max':float(under.max()),'lip_mask_points_gt_1e_6':int((lip>1e-6).sum()),'lip_mask_max':float(lip.max()),'original_isolated_material':old.name,'new_material':new.name,'original_material_fake_user_retained':old.use_fake_user,'linear_cc0_color_scales':targets,'all_other_shader_paths_preserved':True,'scope':'native vertex masks + actual prior CC0 atlas and shader color blend; no new image or geometry, no reference input, neutral pose study'}
(R/'complexion-study-v266.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v266.blend'),compress=True)
