import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v272.blend'))
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def arr(d,a,w):x=np.empty((len(d),w),dtype=np.float32);d.foreach_get(a,x.ravel());return x
B=arr(ks[0].data,'co',3);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(arr(k.data,'co',3)-arr(k.relative_key.data,'co',3))*k.value
skin=np.zeros(n,bool);non=np.zeros(n,bool)
for f in m.polygons:(skin if f.material_index==1 else non)[list(f.vertices)]=True
x,y,z=P.T;ax=abs(x);mask=arr(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1]
data={'all_native_shape_keys':[(k.name,k.value)for k in ks],'native_nasal_keys':{},'near_midline_slices':{}}
for k in ks:
 if 'nose' in k.name.lower():
  D=arr(k.data,'co',3)-arr(k.relative_key.data,'co',3);ds=np.linalg.norm(D,axis=1);q=ds>1e-7
  data['native_nasal_keys'][k.name]={'value':k.value,'changed_points':int(q.sum()),'max_delta_mm':float(ds.max()*1000),'support_bounds_mm':(1000*np.asarray([P[q].min(0),P[q].max(0)])).tolist(),'ranges_xyz_mm':(1000*np.asarray([D[q].min(0),D[q].max(0)])).tolist()}
for h in np.arange(.105,.181,.003):
 q=skin&~non&(abs(z-h)<.0015)&(ax<.037)&(y<-.060)
 if q.sum():
  pts=P[q];ix=np.flatnonzero(q);order=ix[np.argsort(y[ix])];start=order[:min(len(order),12)]
  data['near_midline_slices'][str(round(h*1000))]={'count':int(q.sum()),'anterior_min_y_mm':float(y[q].min()*1000),'anterior_max_abs_x_mm':float(ax[q&(y<y[q].min()+.008)].max()*1000),'frontmost_points_xyz_mm':np.round(P[start]*1000,2).tolist(),'frontmost_mask':np.round(mask[start],3).tolist()}
(R/'nose-anatomy-inventory-v272.json').write_text(json.dumps(data,indent=2))
print(json.dumps(data['native_nasal_keys'],indent=2))
for k,v in data['near_midline_slices'].items():print(k,v['count'],round(v['anterior_min_y_mm'],2),round(v['anterior_max_abs_x_mm'],2),v['frontmost_points_xyz_mm'][:3],v['frontmost_mask'][:3])
