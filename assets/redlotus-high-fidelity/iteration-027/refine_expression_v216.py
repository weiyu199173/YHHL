import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v215.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];keys=o.data.shape_keys.key_blocks
changes={'mouth-angles-up':.60,'mouth-scale-horiz-decr':.06,'mouth-lowerlip-volume-decr':.08,'mouth-upperlip-volume-decr':.02,'mouth-cupidsbow-incr':.33}
deltas=[];before={}
for name,val in changes.items():
 k=keys['Native face • '+name];before[name]=k.value;deltas.append((k,val-k.value));k.value=val
basis=keys[0];moved=[]
from mathutils import Vector
for i,v in enumerate(basis.data):
 delta=Vector((0,0,0))
 for k,amount in deltas:delta+=(k.data[i].co-v.co)*amount
 if delta.length>1e-8:
  moved.append((delta.length,tuple(o.matrix_world@v.co)))
assert len(moved)>0
bounds=[[min(z[1][i] for z in moved),max(z[1][i] for z in moved)] for i in range(3)]
assert bounds[2][0]>.040 and bounds[2][1]<.145,bounds
# Isolate subtle vertical lip lines to the verified green vermilion mask.
skin=bpy.data.materials['CC0 skin – native UV'];n=skin.node_tree.nodes;l=skin.node_tree.links;p=n['Principled BSDF']
assert n['Color Attribute'].layer_name=='MakeupMasksV11'
mask=n['Separate Color'].outputs['Green'];old=p.inputs['Normal'].links[0].from_socket
def mk(t,name):
 a=n.new(t);a.name=a.label=name;return a
scale=mk('ShaderNodeVectorMath','V216 irregular lip striation metric scale');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1250,650,220);l.new(n['V213 local metric skin coordinates'].outputs['Object'],scale.inputs[0])
noise=mk('ShaderNodeTexNoise','V216 subtle vertical lip folds');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.0;noise.inputs['Distortion'].default_value=.15;l.new(scale.outputs['Vector'],noise.inputs['Vector'])
weight=mk('ShaderNodeMath','V216 lip-only mask strength');weight.operation='MULTIPLY';weight.inputs[1].default_value=.40;l.new(mask,weight.inputs[0])
bump=mk('ShaderNodeBump','V216 lip microgeometry on original normals');bump.inputs['Distance'].default_value=.00016;l.new(weight.outputs[0],bump.inputs['Strength']);l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(old,bump.inputs['Normal']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
info={'parent':'V215','purpose':'relaxed mouth shape and genuine lip microstructure','native_values_before':before,'native_values_after':changes,'actual_changed_vertices':len(moved),'actual_max_delta_m':max(z[0] for z in moved),'actual_affected_world_bounds_m':bounds,'outside_bounds_unchanged':True,'native_shape_keys':len(keys)-1,'packed_texture_hashes':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'not_visually_accepted':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v216.blend'),compress=True)
(R/'expression-study-v216.json').write_text(json.dumps(info,indent=2));print(json.dumps(info))
