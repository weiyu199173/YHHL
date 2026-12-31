import bpy,json,math
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v199.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];me=body.data
m=next(m for m in me.materials if m.name=='CC0 skin – native UV');nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
# The source has cooler skin, dusty rose cheeks and restrained smoky eye makeup.
# Hand-directed local native vertex masks on the actual organic face; preserve
# the entire existing CC0 native UV texture, prior makeup chain and normals.
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
at=me.color_attributes.new(name='V200ActualFaceToneZones',type='FLOAT_COLOR',domain='POINT')
M=body.matrix_world;counts=[0,0,0,0];ranges=[0,0,0,0]
for v in me.vertices:
 x,y,z=M@v.co;X=abs(x)
 front=sm((.012-y)/.045);region=sm((z-.052)/.024)*sm((.264-z)/.045)*front
 # Broad soft cheek pigment, restricted to actual cheeks rather than the middle of the nose.
 cheek=g(z,.137,.025)*g(X,.052,.025)*sm((X-.021)/.024)*front*region
 # Restrained muted upper/lower orbital skin, not the separate eye globes.
 orbital=(.7*g(z,.177,.010)+.47*g(z,.151,.0065))*g(X,.036,.022)*sm((X-.009)/.013)*front*region
 # Actual anterior lips only; smooth boundaries and avoid pigment on the chin.
 lip=g(z,.103,.0065)*g(X,0,.021)*sm((-.093-y)/.017)*sm((.030-X)/.005)
 val=[min(1,cheek),min(1,region),min(1,orbital),min(1,lip)]
 at.data[v.index].color=val
 for i,k in enumerate(val):
  if k>.015:counts[i]+=1;ranges[i]=max(ranges[i],k)
assert min(counts)>60,(counts,ranges)
an=nt.nodes.new('ShaderNodeVertexColor');an.layer_name=at.name;an.label='V200 actual sculpted face zone masks'
sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(an.outputs['Color'],sep.inputs['Color'])
old=b.inputs['Base Color'].links[0].from_socket
def layer(prev,mask,strength,color,label):
 mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=strength;nt.links.new(mask,mul.inputs[0])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.label=label
 nt.links.new(mul.outputs[0],mix.inputs[0]);nt.links.new(prev,mix.inputs[1]);mix.inputs[2].default_value=(*color,1);return mix.outputs[0]
out=layer(old,sep.outputs['Green'],.80,(.975,.985,1.16),'V200 cooler neutral face only')
out=layer(out,sep.outputs['Red'],.67,(1.025,.84,.95),'V200 smoky rose cheek tone')
out=layer(out,sep.outputs['Blue'],.57,(.79,.71,.79),'V200 restrained orbital mauve pigment')
out=layer(out,an.outputs['Alpha'],.56,(.92,.75,.80),'V200 restrained rose lip tone')
nt.links.new(out,b.inputs['Base Color'])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v200-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v200.blend'),compress=True)
(R/'native-face-tone-study-v200.json').write_text(json.dumps({'actual_face_zone_vertex_counts':dict(zip(['cheek','neutral_face','orbital','lip'],counts)),'actual_mask_maxima':ranges,'native_skin_original_uv_texture_makeup_shading_normals_retained':True,'original_eye_geometry_and_eye_material_untouched':True,'no_reference_pixels':True,'draft_not_accepted':True},indent=2))
