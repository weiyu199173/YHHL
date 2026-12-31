import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v216.blend'))
eye=bpy.data.objects['Separate organic eyes'];shell=bpy.data.materials['V215 thin optical cornea • bounded Fresnel reflection'];nodes=shell.node_tree.nodes
math=next(n for n in nodes if n.type=='MATH' and n.operation=='MINIMUM');gloss=next(n for n in nodes if n.type=='BSDF_GLOSSY')
inner=next(n for n in bpy.data.materials['Separate organic eyes'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
changes={'outer_max_reflection':[float(math.inputs[1].default_value),.085],'outer_roughness':[float(gloss.inputs['Roughness'].default_value),.16],'inner_specular':[float(inner.inputs['Specular IOR Level'].default_value),.045]}
math.inputs[1].default_value=.085;gloss.inputs['Roughness'].default_value=.16;inner.inputs['Specular IOR Level'].default_value=.045
# Soften the smile geometry without removing the local lip microstructure.
body=bpy.data.objects['Continuous organic body and flexible suit'];keys=body.data.shape_keys.key_blocks
vals={'mouth-angles-up':.37,'mouth-lowerlip-volume-decr':.15,'mouth-upperlip-volume-decr':.04,'mouth-cupidsbow-incr':.36}
deltas=[];old={}
for name,val in vals.items():
 k=keys['Native face • '+name];old[name]=float(k.value);deltas.append((k,val-k.value));k.value=val
moved=[]
for i,v in enumerate(keys[0].data):
 d=Vector((0,0,0))
 for k,w in deltas:d+=(k.data[i].co-v.co)*w
 if d.length>1e-8:moved.append((d.length,tuple(body.matrix_world@v.co)))
bounds=[[min(z[1][i] for z in moved),max(z[1][i] for z in moved)] for i in range(3)]
assert bounds[2][0]>.040 and bounds[2][1]<.145
assert len(eye.data.vertices)==1064 and len(keys)==35
info={'parent':'V216','eye_layer_changes':changes,'mouth_before':old,'mouth_after':vals,'changed_vertices':len(moved),'max_delta_m':max(z[0] for z in moved),'bounds_world_m':bounds,'native_shape_keys':34,'packed_hashes':{i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images},'no_user_acceptance':True}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v217.blend'),compress=True)
(R/'face-study-v217.json').write_text(json.dumps(info,indent=2));print(json.dumps(info))
