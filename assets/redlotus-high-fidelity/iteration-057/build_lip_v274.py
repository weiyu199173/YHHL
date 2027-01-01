"""V274: reversible native vertex-colored vermilion optical response.
No geometry change, no external images, no editing of old shared material."""
import bpy,numpy as np,json,hashlib,os
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v273.blend'))
v=os.getenv('RL_VARIANT','A');o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;N=len(m.vertices)
def arr(data,attr,w,dtype=np.float32):
 a=np.empty((len(data),w),dtype=dtype);data.foreach_get(attr,a.ravel());return a
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
P=arr(ks[0].data,'co',3)
for k in ks[1:]:
 if k.value:P+=(arr(k.data,'co',3)-arr(k.relative_key.data,'co',3))*k.value
assert len(ks)-1==49
skin=np.zeros(N,bool);non=np.zeros(N,bool)
for f in m.polygons:(skin if f.material_index==1 else non)[list(f.vertices)]=True
strict=skin&~non;g=arr(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1];blue=arr(m.color_attributes['V266 native local complexion'].data,'color',4)[:,2]
old_attrs={a.name:sha(arr(a.data,'color',4))for a in m.color_attributes};old_keys={k.name:sha(arr(k.data,'co',3))for k in ks}
x,y,z=P.T;ax=abs(x+.0005)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
# Real native explicit G and previous localized blue masks combined; smooth
# anatomical support has no rectangular color edge. Observed true lip mask z 80–100mm.
core=strict.astype(np.float32)*sm(.16,.72,g)*sm(.015,.29,blue)*sm(.079,.083,z)*(1-sm(.097,.101,z))*(1-sm(.019,.024,ax))*(1-sm(-.100,-.093,y))
upper=sm(.0897,.0934,z)
lower=1-upper
a=core*upper;b=core*lower;c=b*np.exp(-.5*(ax/.0115)**2-.5*((z-.0858)/.0046)**2)
# R / G / B independent anatomical weight fields, alpha 1; zero elsewhere.
C=np.column_stack((a,b,c,np.ones(N))).astype(np.float32)
changed=np.any(C[:,:3]>1e-7,axis=1)
assert 150<changed.sum()<450 and not changed[~strict].any() and not changed[(z<=.079)|(z>=.101)|(ax>=.024)|(y>=-.093)].any()
attrname='V274 native upper lower vermilion optical weights'
attr=m.color_attributes.new(name=attrname,type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',C.ravel())
old=m.materials[1];assert old.name.startswith('V266 skin');old.use_fake_user=True
mat=old.copy();mat.name='V274 skin • restrained native vermilion optical detail';mat.use_fake_user=False;m.materials[1]=mat
nt=mat.node_tree;nodes=nt.nodes;links=nt.links;p=nodes['Principled BSDF']
def new(typ,name,loc):
 n=nodes.new(typ);n.name='V274 '+name;n.label=n.name;n.location=loc;return n
def prior(s):
 l=p.inputs[s].links[0];out=l.from_socket;links.remove(l);return out
def mul(inp,fac,color,name,loc):
 n=new('ShaderNodeMixRGB',name,loc);n.blend_type='MULTIPLY';links.new(inp,n.inputs[1]);links.new(fac,n.inputs[0]);n.inputs[2].default_value=(*color,1.);return n.outputs[0]
def scale(inp,f,name,loc):
 n=new('ShaderNodeMath',name,loc);n.operation='MULTIPLY';links.new(inp,n.inputs[0]);n.inputs[1].default_value=f;return n.outputs[0]
def mixscalar(orig,fac,target,name,loc):
 n=new('ShaderNodeMix',name,loc);n.data_type='FLOAT';n.clamp_factor=True;links.new(fac,n.inputs[0]);links.new(orig,n.inputs[2]);n.inputs[3].default_value=target;return n.outputs[0]
col=new('ShaderNodeVertexColor','true native vermilion weights',(900,-900));col.layer_name=attrname
sep=new('ShaderNodeSeparateColor','upper lower central vermilion',(1100,-900));sep.mode='RGB';links.new(col.outputs['Color'],sep.inputs[0])
# A / B: modest reshading vs stronger contrast, retain underlying CC0 color variation.
params={
'A':{'upper':(.77,.60,.67),'lower':(.91,.76,.81),'upper_factor':.80,'lower_factor':.66,'rough_weight':.40,'rough_target':.36,'spec_weight':.20,'spec_target':.43},
'B':{'upper':(.66,.40,.51),'lower':(.83,.58,.69),'upper_factor':.92,'lower_factor':.78,'rough_weight':.63,'rough_target':.30,'spec_weight':.30,'spec_target':.49}}[v]
ur=scale(sep.outputs['Red'],params['upper_factor'],'upper color intensity',(1300,-850))
lr=scale(sep.outputs['Green'],params['lower_factor'],'lower color intensity',(1300,-990))
base=prior('Base Color');base=mul(base,ur,params['upper'],'atlas-preserving upper vermilion tone',(1520,-740));base=mul(base,lr,params['lower'],'atlas-preserving lower vermilion tone',(1750,-740));links.new(base,p.inputs['Base Color'])
rw=scale(sep.outputs['Blue'],params['rough_weight'],'central lower lip roughness amount',(1300,-1130));rough=mixscalar(prior('Roughness'),rw,params['rough_target'],'bounded center lower lip roughness',(1520,-1130));links.new(rough,p.inputs['Roughness'])
sw=scale(sep.outputs['Blue'],params['spec_weight'],'central lower lip specular amount',(1300,-1300));spec=mixscalar(prior('Specular IOR Level'),sw,params['spec_target'],'restrained lower lip specular response',(1520,-1300));links.new(spec,p.inputs['Specular IOR Level'])
# Existing micro-normal, SSS, original attrs and all shapes intact.
assert all(sha(arr(m.color_attributes[n].data,'color',4))==h for n,h in old_attrs.items())
assert all(sha(arr(ks[n].data,'co',3))==h for n,h in old_keys.items())
assert old.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.name=='V266 anatomically local warm lip correction'
assert len(mat.node_tree.nodes)>len(old.node_tree.nodes)
def stat(a):q=a[a>1e-7];return {'positive_points':len(q),'median':float(np.median(q)),'max':float(q.max())}
proof={'variant':v,'baseline':'V273','native_vertices':N,'strict_skin_positive_mask_points':int(changed.sum()),'actual_world_support_mm':[np.min(P[changed],0).tolist(),np.max(P[changed],0).tolist()],'new_native_attribute':attrname,'attribute_sha256':sha(arr(attr.data,'color',4)),'native_mask_fields':{'upper':stat(C[:,0]),'lower':stat(C[:,1]),'central_lower':stat(C[:,2])},'parameters':params,'old_attribute_hashes':old_attrs,'old_shape_key_hashes':old_keys,'existing_material':old.name,'new_material':mat.name,'old_node_count':len(old.node_tree.nodes),'new_node_count':len(mat.node_tree.nodes),'old_material_kept_fake_user':old.use_fake_user,'unchanged_original_geometry_uv_and_shader_normal_sss':True,'no_new_images':True,'geometry_change':False}
proof['actual_world_support_mm']=(1000*np.array(proof['actual_world_support_mm'])).tolist()
(R/'lip-material-study-v274.json').write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items()if k not in ('old_attribute_hashes','old_shape_key_hashes')})
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v274.blend'),compress=True)
