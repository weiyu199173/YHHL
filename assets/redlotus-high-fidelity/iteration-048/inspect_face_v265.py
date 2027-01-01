import bpy,numpy as np,json
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath='recovered-master-v264.blend')
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks;n=len(m.vertices)
def get(data,attr='co',width=3,dtype=np.float32):
 a=np.empty((len(data),width),dtype=dtype);data.foreach_get(attr,a.ravel());return a
B=get(ks[0].data);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
skin=np.zeros(n,bool)
for f in m.polygons:
 if f.material_index==1:skin[list(f.vertices)]=True
x,y,z=P.T;mask=get(m.color_attributes['MakeupMasksV11'].data,'color',4)
# Actual source anterior profile minima and max width by height (front of head only).
bands=[]
for h in np.arange(.075,.251,.004):
 q=skin&(np.abs(z-h)<.0028)&(y<-.045)
 central=q&(abs(x)<.008)
 if central.any():
  i=np.where(central)[0][np.argmin(y[central])]
  bands.append({'z_band_mm':round(float(h*1000),1),'anterior_center_native_vertex':int(i),'xyz_mm':(P[i]*1000).tolist(),'band_width_mm':float(np.ptp(x[q])*1000),'n':int(q.sum())})
v=[]
for i in np.where(skin&(z>.065)&(z<.24)&(y<-.035))[0]:
 v.append({'i':int(i),'xyz_mm':(P[i]*1000).tolist(),'mask':mask[i].tolist()})
d={'shape_keys':[{'name':k.name,'value':k.value}for k in ks],'body_vertex_count':n,'material_names':[x.name for x in m.materials],'profile_bands':bands,'anterior_face_points':v}
json.dump(d,open('face-inventory-v265.json','w'),indent=2)
print('keys',len(ks)-1,'anterior',len(v),'bands',len(bands))
