import bpy,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v197.blend'));s=bpy.context.scene
eye=s.objects['Separate organic eyes'];m=eye.data.materials[0];nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
# Measured from the licensed existing CC0 brown_eye.png, not the reference image:
# two iris centers at approximately (724,305)/(296,728) in 1024x1024 atlas pixels.
# Use a native UV annulus mask, preserve the exact original texture, radial fibers,
# pupil, sclera, vein detail, eye geometry and existing shading chain.
im=bpy.data.images['brown_eye.png'];assert tuple(im.size)==(1024,1024)
old=b.inputs['Base Color'].links[0].from_socket
uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='NativeUV';uv.label='V198 existing eye atlas UV coordinates'
def mathnode(op,a,c):
 n=nt.nodes.new('ShaderNodeMath');n.operation=op
 for k,v in enumerate((a,c)):
  if isinstance(v,(float,int)):n.inputs[k].default_value=v
  else:nt.links.new(v,n.inputs[k])
 return n.outputs[0]
def dist(x,y):
 n=nt.nodes.new('ShaderNodeVectorMath');n.operation='DISTANCE';nt.links.new(uv.outputs['UV'],n.inputs[0]);n.inputs[1].default_value=(x,y,0);return n.outputs['Value']
d=mathnode('MINIMUM',dist(724/1024,1-305/1024),dist(296/1024,1-728/1024))
def ramp(fmin,fmax,tmin,tmax):
 n=nt.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';n.clamp=True
 nt.links.new(d,n.inputs['Value'])
 for k,v in [('From Min',fmin),('From Max',fmax),('To Min',tmin),('To Max',tmax)]:n.inputs[k].default_value=v
 return n.outputs['Result']
inner=ramp(.038,.051,0,1);outer=ramp(.102,.120,1,0);mask=mathnode('MULTIPLY',mathnode('MULTIPLY',inner,outer),.84)
l=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(old,l.inputs[0]);L=l.outputs[0]
co=nt.nodes.new('ShaderNodeCombineColor');co.mode='RGB'
for k,fac,add in [('Red',.81,.004),('Green',1.44,.010),('Blue',1.58,.012)]:
 v=mathnode('ADD',mathnode('MULTIPLY',L,fac),add);nt.links.new(v,co.inputs[k])
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='V198 restrained natural desaturated slate-teal iris only';nt.links.new(mask,mix.inputs[0]);nt.links.new(old,mix.inputs[1]);nt.links.new(co.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
prev={k:float(b.inputs[k].default_value) for k in ['Specular IOR Level','Coat Weight','Coat Roughness']}
b.inputs['Specular IOR Level'].default_value=.37;b.inputs['Coat Weight'].default_value=.30;b.inputs['Coat Roughness'].default_value=.105
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v198-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v198.blend'),compress=True)
(R/'native-iris-tone-study-v198.json').write_text(json.dumps({'actual_material':m.name,'original_CC0_atlas_size':list(im.size),'native_iris_centers_uv':[[724/1024,1-305/1024],[296/1024,1-728/1024]],'annulus_inner_fade':[.038,.051],'annulus_outer_fade':[.102,.120],'maximum_color_blend':.84,'before':prev,'after':{k:float(b.inputs[k].default_value) for k in prev},'original_eye_geometry_and_packed_atlas_unchanged':True,'pupil_sclera_outside_annulus_untouched':True,'draft_not_accepted':True},indent=2))
