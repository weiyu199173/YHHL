import bpy,numpy as np,json,hashlib
from pathlib import Path
D=Path.cwd()/'fit-010';s=bpy.context.scene;d=np.load(D/'V285-gnm-12-neutral-identities.npz')
for o in list(s.objects):
 if o.type=='MESH' and o.name not in ('V285 GNM identity 04','V285 GNM identity 08'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.type not in ('MESH','CURVE','CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
rows=[]
for n,k in [('V285 GNM identity 04',4),('V285 GNM identity 08',8)]:
 ob=bpy.data.objects[n];a=np.empty(17821*3,np.float32);ob.data.vertices.foreach_get('co',a);v=d['vertices'][k-1];assert np.array_equal(a.reshape(-1,3),np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32));x=-.18 if k==4 else .18;ob.location=(x,0,-.24);ob.hide_render=False
 for o in s.objects:
  if o.type=='CURVE' and o.name.startswith(f'GNM {k:02d} brow'):
   o.location=ob.location;o.hide_render=False;rows.append({'name':o.name,'strands':len(o.data.splines)})
bpy.ops.outliner.orphans_purge(do_recursive=True);assert len([o for o in s.objects if o.type=='MESH'])==2;assert len(rows)==4;assert not bpy.data.libraries and not bpy.data.texts
p=D/'V285-two-heads-independent-brow-review.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
json.dump({'head_geometry_exact':True,'brow_curves':rows,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()},open(D/'V285-two-brows-proof.json','w'),indent=2)
print('EXTRACTED',rows)
