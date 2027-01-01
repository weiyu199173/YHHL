import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v273.blend'));o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
def arr(d,a,w):x=np.empty((len(d),w),np.float32);d.foreach_get(a,x.ravel());return x
P=arr(ks[0].data,'co',3)
for k in ks[1:]:
 if k.value:P+=(arr(k.data,'co',3)-arr(k.relative_key.data,'co',3))*k.value
skin=np.zeros(len(P),bool);non=np.zeros(len(P),bool)
for f in m.polygons:(skin if f.material_index==1 else non)[list(f.vertices)]=True
G=arr(m.color_attributes['MakeupMasksV11'].data,'color',4)[:,1];B=arr(m.color_attributes['V266 native local complexion'].data,'color',4)[:,2];x,y,z=P.T;ax=abs(x+.0005);q=skin&~non&(ax<.043)&(z>.070)&(z<.112)&(y<-.090)
out={'native_bands':[],'native_skin_points':int(q.sum())}
for lo in np.arange(.074,.111,.002):
 msk=q&(z>=lo)&(z<lo+.002)&(G>.06)
 if msk.any():out['native_bands'].append({'z_mm':round(lo*1000,1),'n':int(msk.sum()),'g_range':np.percentile(G[msk],[0,50,100]).tolist(),'blue_range':np.percentile(B[msk],[0,50,100]).tolist(),'x_range_mm':(abs(x[msk]).min()*1000,abs(x[msk]).max()*1000),'y_range_mm':(y[msk].min()*1000,y[msk].max()*1000)})
(R/'lip-native-bands-v273.json').write_text(json.dumps(out,indent=2,default=float));print(json.dumps(out,indent=2,default=float))
