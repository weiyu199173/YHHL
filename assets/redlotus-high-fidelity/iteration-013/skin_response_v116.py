import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v115.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];skin=body.data.materials[1];nt=skin.node_tree;bs=nt.nodes.get('Principled BSDF')
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Author a restrained physical response field on actual face geometry, not a projection or generated face pixels.
attr=body.data.color_attributes.get('V116SkinZones') or body.data.color_attributes.new(name='V116SkinZones',type='FLOAT_COLOR',domain='POINT')
make=body.data.color_attributes.get('MakeupMasksV11');counts={'actual_gloss_zone_points':0,'actual_rose_zone_points':0,'lower_lid_makeup_points':0}
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if not .037<z<.255 or X>.090 or y>-.026:attr.data[v.index].color=(0,0,0,1);continue
 f=smooth((-.026-y)/.043)
 # Local soft specular response near nose tip, forehead and outer cheekbone; not universal plastic gloss.
 nose=g(z,.122,.016)*g(X,0,.014)
 forehead=.50*g(z,.211,.036)*g(X,0,.037)
 cheekbone=.43*g(z,.144,.013)*g(X,.040,.016)
 gloss=min(1,(nose+forehead+cheekbone)*f)
 rosy=.55*g(z,.135,.023)*g(X,.043,.020)*f
 attr.data[v.index].color=(gloss,rosy,0,1)
 counts['actual_gloss_zone_points']+=int(gloss>.025);counts['actual_rose_zone_points']+=int(rosy>.025)
 if make and z<.163 and z>.142 and .018<X<.06:
  c=make.data[v.index].color
  atten=.18*g(z,.151,.010)*g(X,.035,.023)*f
  if c[2]>.05:c[2]*=1-atten;counts['lower_lid_makeup_points']+=1
vc=nt.nodes.new('ShaderNodeVertexColor');vc.label='V116 actual local skin response';vc.layer_name=attr.name
sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],sep.inputs['Color'])
if bs.inputs['Roughness'].is_linked:
 orig=bs.inputs['Roughness'].links[0].from_socket
 mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.125;nt.links.new(sep.outputs['Red'],mul.inputs[0])
 sub=nt.nodes.new('ShaderNodeMath');sub.operation='SUBTRACT';nt.links.new(orig,sub.inputs[0]);nt.links.new(mul.outputs[0],sub.inputs[1])
 clamp=nt.nodes.new('ShaderNodeClamp');clamp.inputs['Min'].default_value=.28;clamp.inputs['Max'].default_value=.62;nt.links.new(sub.outputs[0],clamp.inputs[0]);nt.links.new(clamp.outputs[0],bs.inputs['Roughness'])
# Subtle warm vascular appearance at cheek only, maintain existing licensed color source and lips.
if bs.inputs['Base Color'].is_linked:
 orig=bs.inputs['Base Color'].links[0].from_socket
 mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.15;nt.links.new(sep.outputs['Green'],mul.inputs[0])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[2].default_value=(.43,.095,.105,1);nt.links.new(mul.outputs[0],mix.inputs[0]);nt.links.new(orig,mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
for n in nt.nodes:
 if n.type=='BUMP' and abs(n.inputs['Distance'].default_value-.00013)<.000005 and not n.inputs['Strength'].is_linked:n.inputs['Strength'].default_value=.14
bs.inputs['Specular IOR Level'].default_value=.36;bs.inputs['Subsurface Weight'].default_value=.078
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v116-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v116.blend'),compress=True)
(R/'skin-response-study-v116.json').write_text(json.dumps({'counts':counts,'maximum_roughness_reduction':.125,'local_cheek_tint_mixing_max':.15,'licensed_skin_texture_preserved':True,'draft_not_accepted':True},indent=2))
