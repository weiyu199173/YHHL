import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v151.blend'));s=bpy.context.scene;gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
# Reference chest shows natural specular textile folds rather than prominent free-floating angular
# metal-like zigzags; original dark panel seam remains. Preserve six prior ornamental curves separately.
old=[o for o in s.objects if not o.hide_render and 'fine upper chest original decorative stitch' in o.name]
assert len(old)==6
for o in old:hide(o)
def G(x,c,w):return math.exp(-((x-c)/w)**2)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
me=gar.data;at=me.color_attributes['CostumeColor'];norms=[v.normal.copy() for v in me.vertices];mask=me.color_attributes.new(name='V152ActualFabricFinish',type='FLOAT_COLOR',domain='POINT');at=me.color_attributes['CostumeColor'];n=0;mx=0;mcount=0
for v,norm in zip(me.vertices,norms):
 x,y,z=v.co;X=abs(x);c=at.data[v.index].color
 if c[0]<.06 or c[0]<2.2*c[1]:mask.data[v.index].color=(.5,0,0,1);continue
 f=smooth((-.015-y)/.055);side=1 if x>0 else -1
 # Actual restrained, asymmetrical fabric tension ridges near source chest; not metallic wires.
 w=f*G(z,-.12,.066)*smooth((X-.017)/.025)*smooth((.112-X)/.03)
 r=.0017*G(z,-.090-.35*(X-.04)+.0035*math.sin(58*x),.0065)+.0014*G(z,-.136+.22*(X-.055)+side*.002,.0088)+.0016*G(z,-.166-.24*(X-.07),.0080)
 d=w*r
 if d>.00006:v.co+=norm*d;n+=1;mx=max(mx,d)
 # Preserve real scarlet jacket satin, slightly rougher leg leather; bounded local finish field.
 thigh=G(z,-.72,.22)*smooth((X-.025)/.040)*smooth((.22-X)/.035)
 chest=f*G(z,-.13,.13)*smooth((.13-X)/.04)
 q=max(0,min(1,.5+.32*thigh-.16*chest));mask.data[v.index].color=(q,0,0,1);mcount+=1
me.update();m=me.materials[0];nt=m.node_tree;b=nt.nodes['Principled BSDF'];assert b.inputs['Roughness'].is_linked
orig=b.inputs['Roughness'].links[0].from_socket
vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=mask.name;sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],sep.inputs['Color']);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.86;mr.inputs['To Max'].default_value=1.19;nt.links.new(sep.outputs['Red'],mr.inputs['Value']);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';nt.links.new(orig,mul.inputs[0]);nt.links.new(mr.outputs['Result'],mul.inputs[1]);nt.links.new(mul.outputs[0],b.inputs['Roughness'])
assert n>150 and len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v152-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v152.blend'),compress=True)
(R/'jacket-surface-study-v152.json').write_text(json.dumps({'old_angular_chest_stitches_archived':len(old),'actual_new_crease_vertices':n,'maximum_displacement_mm':mx*1000,'actual_local_fabric_finish_vertices':mcount,'licensed_texture_and_editable_geometry_preserved':True,'draft_not_accepted':True},indent=2))
