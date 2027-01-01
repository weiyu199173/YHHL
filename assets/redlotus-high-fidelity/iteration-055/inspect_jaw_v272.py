import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v271.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def arr(d,a,w):x=np.empty((len(d),w),dtype=np.float32);d.foreach_get(a,x.ravel());return x
B=arr(ks[0].data,'co',3);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(arr(k.data,'co',3)-arr(k.relative_key.data,'co',3))*k.value
skin=np.zeros(n,bool)
for f in m.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
x,y,z=P.T;ax=abs(x);mask=arr(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
slices={}
for h in np.arange(.015,.151,.005):
 q=skin&(abs(z-h)<.0025)&(y<-.025)
 if q.sum():
  ix=np.flatnonzero(q);t=P[q];slices[str(round(h*1000))]={'count':len(ix),'xmin_mm':float(t[:,0].min()*1000),'xmax_mm':float(t[:,0].max()*1000),'ymin_mm':float(t[:,1].min()*1000),'ymax_mm':float(t[:,1].max()*1000),'anterior_midline_ymin_mm':float(P[q&(ax<.015),1].min()*1000)if (q&(ax<.015)).any()else None,'max_abs_x_mm':float(abs(t[:,0]).max()*1000)}
r={'native_skin_y_slices':slices,'all_native_shape_keys':[(k.name,k.value)for k in ks],'actual_skin_vertices':int(skin.sum()),'jaw_keys':{}}
for k in ks:
 if any(tag in k.name.lower()for tag in ('jaw','chin','mandib','mouth','lower-face')):
  D=arr(k.data,'co',3)-arr(k.relative_key.data,'co',3);ds=np.linalg.norm(D,axis=1);q=ds>1e-7
  r['jaw_keys'][k.name]={'value':k.value,'changed_points':int(q.sum()),'max_delta_mm':float(ds.max()*1000),'actual_support_world_bounds_mm':[np.min(P[q],axis=0).tolist(),np.max(P[q],axis=0).tolist()]if q.any()else []}
(R/'jaw-anatomy-inventory-v271.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
