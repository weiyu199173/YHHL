"""Editable physically-inspired skin subdermal, pore and roughness regions. No reference image projection."""
import bpy,math,json,statistics as st,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v250.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
ids={i for p in m.polygons if p.material_index==1 for i in p.vertices}
def clamp(x):return min(1,max(0,x))
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def gauss(x,z,cx,cz,sx,sz):return math.exp(-.5*((x-cx)/sx)**2-.5*((z-cz)/sz)**2)
masks=m.color_attributes.new(name='V251 native face optical zones',type='FLOAT_COLOR',domain='POINT')
a=m.color_attributes['MakeupMasksV11'];samples=[];by_region={}
for i in range(len(m.vertices)):
 if i not in ids:masks.data[i].color=(0,0,0,0);continue
 p=ks[0].data[i].co.copy()
 for k in ks[1:]:
  if k.value:p+=(k.data[i].co-k.relative_key.data[i].co)*k.value
 x,y,z=o.matrix_world@p;ax=abs(x)
 # Start from the actual native shape-key positions, not evaluated subdivision indices.
 front=smooth(.040,.079,-y)*smooth(.038,.060,z)*(1-smooth(.220,.250,z))*(1-smooth(.074,.091,ax))
 lip=clamp(a.data[i].color[1]);protect=1-smooth(.06,.42,lip);face=front*protect
 cheek=gauss(ax,z,.042,.126,.022,.022)
 nose=gauss(ax,z,.006,.124,.013,.021)
 browsoft=gauss(ax,z,.034,.158,.018,.012)
 forehead=gauss(ax,z,.020,.203,.027,.027)
 chin=gauss(ax,z,.012,.066,.020,.012)
 # Scattering proxy, pore density and diffuse vascular-tint propensity are separate editable channels.
 scattering=clamp(.18+.50*cheek+.33*nose+.22*browsoft+.14*chin)
 pores=clamp(.18+.64*nose+.35*cheek+.22*forehead+.16*chin)
 vessels=clamp(.70*cheek+.35*nose+.24*browsoft)
 masks.data[i].color=(scattering,pores,vessels,face)
 if face>.05:samples.append(dict(index=i,x=x,y=y,z=z,sss=scattering,pore=pores,vessel=vessels,coverage=face))
for name,region in {'forehead':(.015,-.108,.204),'nose':(.0,-.122,.125),'cheek':(.043,-.096,.120),'under_eye':(.032,-.102,.150),'chin':(.0,-.103,.064),'lip':(.0,-.110,.085)}.items():
 q=min(samples if name!='lip' else [dict(index=i,x=0,y=0,z=0,sss=0,pore=0,vessel=0,coverage=0)for i in []] or samples,key=lambda p:(p['x']-region[0])**2+(p['y']-region[1])**2+(p['z']-region[2])**2);by_region[name]=q
# Retain original graph as a recoverable material and preserve all prior color masks and UVs.
old=m.materials[1];old.use_fake_user=True;ma=old.copy();ma.name='V251 skin • region-aware optical response';m.materials[1]=ma
t=ma.node_tree;n=t.nodes;l=t.links;p=n['Principled BSDF']
def new(ty,name):
 q=n.new(ty);q.name=name;q.label=name;q.location=(1600+250*(len(n)%5),-1800-180*(len(n)//5));return q
def scalar(inp,a,b,name):
 q=new('ShaderNodeMapRange',name);q.clamp=True;q.inputs['From Min'].default_value=0;q.inputs['From Max'].default_value=1;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;l.new(inp,q.inputs['Value']);return q.outputs['Result']
def op(operation,a,b,name):
 q=new('ShaderNodeMath',name);q.operation=operation
 for i,v in enumerate((a,b)):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def blend(fac,a,b,name):
 # scalar mix: a*(1-fac)+b*fac, explicit math to preserve exact old response outside coverage.
 return op('ADD',op('MULTIPLY',a,op('SUBTRACT',1,fac,name+' complement'),name+' old'),op('MULTIPLY',b,fac,name+' local'),name)
vc=new('ShaderNodeVertexColor','V251 authored optical regions');vc.layer_name=masks.name
sep=new('ShaderNodeSeparateColor','V251 scatter pore vascular channels');sep.mode='RGB';l.new(vc.outputs['Color'],sep.inputs['Color']);r,g,b=sep.outputs['Red'],sep.outputs['Green'],sep.outputs['Blue'];cov=vc.outputs['Alpha']
weight=blend(cov,.16,scalar(r,.092,.152,'V251 scattering weight local range'),'V251 independent subdermal weight');l.new(weight,p.inputs['Subsurface Weight'])
scale=blend(cov,.0032,scalar(r,.00115,.00235,'V251 scattering length metres'),'V251 variable scattering length');l.new(scale,p.inputs['Subsurface Scale'])
# Existing native Voronoi pores are retained but density response varies by region.
pore=n['V213 shallow metric pores on existing native normals'];l.new(blend(cov,.20,scalar(g,.085,.27,'V251 local pore normal strength'),'V251 region-dependent pore relief'),pore.inputs['Strength'])
# Additional fine normal response (not geometry displacement; compensated near vermilion).
coord=n['V213 local metric skin coordinates'];noise=new('ShaderNodeTexNoise','V251 fine epidermal network ~0.18mm');noise.inputs['Scale'].default_value=5500;noise.inputs['Detail'].default_value=1.35;noise.inputs['Roughness'].default_value=.53;l.new(coord.outputs['Object'],noise.inputs['Vector'])
fine=new('ShaderNodeBump','V251 restrained epidermal micro-normal');fine.inputs['Distance'].default_value=.000025
l.new(op('MULTIPLY',cov,scalar(g,.08,.22,'V251 fine relief by pore response'),'V251 masked fine relief'),fine.inputs['Strength']);l.new(noise.outputs['Fac'],fine.inputs['Height']);l.new(pore.outputs['Normal'],fine.inputs['Normal']);l.new(fine.outputs['Normal'],n['V216 lip microgeometry on original normals'].inputs['Normal'])
# Preserve V240 roughness response and add bounded local dry-versus-oily contrast.
existing=n['V240 bounded complexion roughness'].outputs['Result']
dry=scalar(g,.055,-.018,'V251 regional dry-oily correction');corr=op('MULTIPLY',cov,dry,'V251 face-only correction');rough=op('ADD',existing,corr,'V251 coherent roughness overlay')
c=new('ShaderNodeClamp','V251 bounded physical roughness');c.inputs['Min'].default_value=.27;c.inputs['Max'].default_value=.75;l.new(rough,c.inputs['Value']);l.new(c.outputs[0],p.inputs['Roughness'])
# No diffuse edit in this isolated trial.
res={'source':'V250','candidate':'V251','original_material_archived':old.name,'candidate_material':ma.name,'actual_native_vertices':len(m.vertices),'native_skin_vertices':len(ids),'actual_positive_coverage_vertices':len(samples),'actual_attribute':masks.name,'actual_shader_node_count':len(n),'regions':by_region,'actual_mask_distribution':{k:[min(q[k]for q in samples),st.median(q[k]for q in samples),max(q[k]for q in samples)] for k in ('sss','pore','vessel','coverage')},'subsurface_local_weight_range':[.092,.152],'subsurface_local_scale_m':[.00115,.00235],'baseline_weight_scale':[.16,.0032],'fine_bump_metric_distance_m':.000025,'native_geometry_and_original_diffuse_unchanged':True,'scope':'region artistry proxies not measured tissue or clinical data'}
(R/'skin-optical-study-v251.json').write_text(json.dumps(res,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v251.blend'),compress=True);print(res)
