import bpy,numpy as np,hashlib,json
from pathlib import Path
D=Path.cwd()/'fit-010';s=bpy.context.scene;d=np.load(D/'V285-gnm-12-neutral-identities.npz');p=json.load(open(D/'V285-native-proof.json'));report=[]
for i,v in enumerate(d['vertices']):
 o=bpy.data.objects[f'V285 GNM identity {i+1:02d}'];assert len(o.data.vertices)==17821 and len(o.data.polygons)==17662
 a=np.empty((17821,3),np.float32);o.data.vertices.foreach_get('co',a.ravel());target=np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32)
 assert np.array_equal(a,target)
 u=np.empty(17662*4*2,np.float32);o.data.uv_layers['GNM official UDIM'].data.foreach_get('uv',u);assert np.array_equal(u,d['quad_uvs_udim'].ravel())
 arr=np.empty(17662*4,np.int32);o.data.polygons.foreach_get('vertices',arr);assert np.array_equal(arr,d['quads'].ravel())
 report.append({'identity':i+1,'coordinates_exact':True,'quad_topology_exact':True,'uv_exact':True,'vertices':len(o.data.vertices),'quads':len(o.data.polygons),'vertex_groups':len(o.vertex_groups)})
assert len([o for o in s.objects if o.type=='MESH'])==12;assert len(bpy.data.libraries)==0;assert len(bpy.data.texts)==0;assert all(i.type=='RENDER_RESULT' and not i.packed_file for i in bpy.data.images)
json.dump({'reopen_pass':True,'identities':report,'images':0,'texts':0,'libraries':0},open(D/'V285-reopened-proof.json','w'),indent=2)
print('REOPENED_AND_VERIFIED',len(report))
