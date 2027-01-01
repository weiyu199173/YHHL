import bpy,numpy as np,json
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v271.blend'));o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
def get(q,a='co',w=3):d=np.empty((len(q),w),np.float32);q.foreach_get(a,d.ravel());return d
B=get(ks[0].data);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
x,y,z=P.T;ax=abs(x)
skin=np.zeros(len(B),bool);non=np.zeros(len(B),bool)
for f in m.polygons:
 (skin if f.material_index==1 else non)[list(f.vertices)]=True
regions={'anterior_chin':skin&~non&(z>.055)&(z<.078)&(y<-.079)&(ax<.035),
'underchin_flat':skin&~non&(z>.053)&(z<.069)&(y<-.055)&(y>-.094)&(ax<.035),
'lateral_jaw':skin&~non&(z>.065)&(z<.105)&(y<-.040)&(ax>.028)&(ax<.070)}
r={}
for name in ('Native face • soft-jaw-shape','Native face • chin-height-decr','Native face • chin-width-decr','Native face • chin-triangle'):
 d=get(ks[name].data)-get(ks[name].relative_key.data);d[:,0]*=np.sign(x);r[name]={}
 for tag,q in regions.items():
  t=d[q]*1000;v=np.linalg.norm(t,axis=1);print(name,tag,len(t),'delta median',np.median(t,axis=0).round(2),'10/90',np.quantile(t,[.1,.9],axis=0).round(2),'max',v.max())
  r[name][tag]={'points':len(t),'median_delta_signed_lateral_y_z_mm':np.median(t,axis=0).tolist(),'percentile10_90':np.quantile(t,[.1,.9],axis=0).tolist()}
(R/'jaw-delta-diagnostic-v271.json').write_text(json.dumps(r,indent=2))
