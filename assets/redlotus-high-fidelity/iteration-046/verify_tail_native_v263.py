import bpy,numpy as np,json,hashlib
from pathlib import Path
R=Path.cwd();study=json.load(open('lock-section-study-v263.json'));names=[s['object'] for s in study['actual_changed_objects']]
def mesh_sha(arr,attr,k,dtype):
 x=np.empty(len(arr)*k,dtype=dtype);arr.foreach_get(attr,x);return hashlib.sha256(x.tobytes()).hexdigest()
def snapshot(v):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{v}.blend'))
 res={}
 for n in names:
  o=bpy.data.objects[n];d=o.data;matrix=np.array(o.matrix_world,dtype=np.float64);xyz=[];meta={'type':o.type,'matrix':matrix.tolist(),'materials':[m.name if m else None for m in d.materials]}
  if o.type=='MESH':
   a=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',a);xyz=[a.reshape(-1,3)]
   meta.update(topology=mesh_sha(d.loops,'vertex_index',1,np.int32),edge=mesh_sha(d.edges,'vertices',2,np.int32),materials_by_face=mesh_sha(d.polygons,'material_index',1,np.int32),uv={u.name:mesh_sha(u.data,'uv',2,np.float32)for u in d.uv_layers})
  else:
   spl=[]
   for s in d.splines:
    ps=s.bezier_points if s.type=='BEZIER' else s.points
    spl.append((s.type,s.material_index,s.use_cyclic_u,len(ps),[float(p.radius) for p in ps]))
    if s.type=='BEZIER':
     for attr in ('co','handle_left','handle_right'):xyz.append(np.asarray([tuple(getattr(p,attr))for p in ps],dtype=np.float32))
    else:xyz.append(np.asarray([tuple(p.co[:3])for p in ps],dtype=np.float32))
   meta.update(splines_hash=hashlib.sha256(json.dumps(spl).encode()).hexdigest(),bevel_depth=d.bevel_depth,bevel_resolution=d.bevel_resolution,resolution=d.resolution_u)
  a=np.vstack(xyz);world=a@matrix[:3,:3].T+matrix[:3,3]
  res[n]=(meta,world)
 return res
a=snapshot(262);b=snapshot(263);entries=[];bad=0;fixed=0
for n in names:
 old,x=a[n];new,y=b[n];assert old==new and x.shape==y.shape
 d=np.linalg.norm(x-y,axis=1);
 if old['type']=='MESH':
  N=len(x)//16;anchor=np.repeat(np.linspace(0,1,N)<=.12,16)
 else:
  N=len(bpy.data.objects[n].data.splines[0].points);anchor=np.tile(np.linspace(0,1,N)<=.12,len(x)//N)
 bad+=int((d[anchor]>1e-5).sum());fixed+=int(anchor.sum())
 entries.append({'name':n,'native_coordinates':len(x),'loaded_changed_over_1um':int((d>1e-6).sum()),'max_mm':float(d.max()*1000)})
assert bad==0
result={'actual_matched_topology_uv_materials_curve_structure':len(entries),'loaded_native_changed_over_1um':sum(r['loaded_changed_over_1um']for r in entries),'max_loaded_displacement_mm':max(r['max_mm']for r in entries),'tested_anchor_coordinates':fixed,'anchor_displacements_over_10um':bad,'details':entries}
json.dump(result,open('native-tail-invariant-v263.json','w'),indent=2);print({k:v for k,v in result.items() if k!='details'})
