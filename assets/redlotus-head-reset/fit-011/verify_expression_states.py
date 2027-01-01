import bpy,numpy as np,json,hashlib
from pathlib import Path
D=Path.cwd()/'fit-011';d=np.load(D/'V286-08-native-expression-states.npz');p=np.load('fit-010/V285-gnm-12-neutral-identities.npz');s=bpy.context.scene;master=bpy.data.objects['V286 08 | editable native expression keys'];k=master.data.shape_keys.key_blocks
def coords(b):
 a=np.empty(17821*3,np.float32);b.foreach_get('co',a);return a.reshape(-1,3)
def bcoords(v):return np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32)
assert np.array_equal(coords(k[0].data),bcoords(p['vertices'][7]))
proof=[]
for i,state in enumerate(d['names']):
 label=str(state);o=bpy.data.objects[label];assert np.array_equal(coords(o.data.vertices),bcoords(d['vertices'][i]))
 if i:
  assert np.array_equal(coords(k[label].data),bcoords(d['vertices'][i]));assert k[label].value==0
 proof.append({'state':label,'review_mesh_exact':True,'shape_key_exact':True,'vertices':len(o.data.vertices)})
assert len(k)==7;assert len(bpy.data.libraries)==0 and len(bpy.data.texts)==0
json.dump({'basis_exact':True,'keys':len(k),'registry':proof},open(D/'V286-reopened-proof.json','w'),indent=2);print('REOPENED',len(proof))
