import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();body=bpy.context.scene.objects['Continuous organic body and flexible suit'];ks=body.data.shape_keys.key_blocks;basis=ks[0];M=body.matrix_world;mesh=body.data
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
attr=mesh.color_attributes.new(name='V240 original anatomical T-zone response',type='FLOAT_COLOR',domain='POINT')
values=[]
for i,v in enumerate(basis.data):
 p=v.co.copy()
 for k in ks[1:]:
  if abs(k.value)>1e-8:p+=(k.data[i].co-v.co)*k.value
 x,y,z=M@p
 if -.139<y<-.041 and .105<z<.250:
  # Local anatomy-based continuous response, not a projected photograph.
  nose=math.exp(-.5*(x/.012)**2)*math.exp(-.5*((z-.145)/.026)**2)*smooth((z-.105)/.012)
  forehead=.55*math.exp(-.5*(x/.031)**2)*math.exp(-.5*((z-.210)/.023)**2)*smooth((.250-z)/.013)
  v=min(1.,max(nose,forehead))*smooth((-.041-y)/.033)
 else:v=0.
 attr.data[i].color=(v,0.,0.,1.);values.append(v)
m=bpy.data.materials['CC0 skin – native UV'];nt=m.node_tree;N=nt.nodes;L=nt.links;p=N['Principled BSDF'];rough=p.inputs['Roughness'].links[0].from_socket
col=N.new('ShaderNodeVertexColor');col.name='V240 actual anatomical T-zone';col.layer_name=attr.name
sep=N.new('ShaderNodeSeparateColor');sep.name='V240 continuous sebum region';L.new(col.outputs['Color'],sep.inputs['Color'])
mathnode=N.new('ShaderNodeMath');mathnode.operation='MULTIPLY';mathnode.name='V240 T-zone roughness reduction';mathnode.inputs[1].default_value=.095;L.new(sep.outputs['Red'],mathnode.inputs[0])
sub=N.new('ShaderNodeMath');sub.operation='SUBTRACT';sub.name='V240 local roughness after sebum';L.new(rough,sub.inputs[0]);L.new(mathnode.outputs[0],sub.inputs[1])
cl=N.new('ShaderNodeClamp');cl.name='V240 bounded complexion roughness';cl.inputs['Min'].default_value=.27;cl.inputs['Max'].default_value=.72;L.new(sub.outputs[0],cl.inputs['Value'])
for lk in list(p.inputs['Roughness'].links):L.remove(lk)
L.new(cl.outputs[0],p.inputs['Roughness'])
spec=N.new('ShaderNodeMapRange');spec.name='V240 local skin dielectric specularity';spec.inputs['From Min'].default_value=0.;spec.inputs['From Max'].default_value=1.;spec.inputs['To Min'].default_value=.31;spec.inputs['To Max'].default_value=.40;L.new(sep.outputs['Red'],spec.inputs['Value']);L.new(spec.outputs['Result'],p.inputs['Specular IOR Level'])
changes=[]
for name,val in [('Math.006',.43),('Math.007',.48),('Math.008',.45)]:
 s=next(x for x in N[name].inputs[:2] if not x.is_linked);assert s is not None
 old=s.default_value;s.default_value=val;changes.append([name,old,val])
info={'parent':'V239','new_native_point_domain_mask':attr.name,'actual_mask_vertex_count':sum(v>.01 for v in values),'actual_max_value':max(values),'roughness_local_reduction_max':.095,'specular_range':[.31,.40],'original_makeup_mask_multipliers':changes,'geometry_unchanged':True,'original_packed_texture_sha256':{im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images},'draft_not_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v240.blend'),compress=True);(R/'complexion-study-v240.json').write_text(json.dumps(info,indent=2));print(info)
