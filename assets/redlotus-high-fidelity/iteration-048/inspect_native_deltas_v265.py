import bpy,numpy as np,json
bpy.ops.wm.open_mainfile(filepath='recovered-master-v264.blend')
o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data;ks=m.shape_keys.key_blocks
def get(data):
 a=np.empty((len(data),3),dtype=np.float32);data.foreach_get('co',a.ravel());return a
B=get(ks[0].data);P=B.copy()
for k in ks[1:]:
 if k.value:P+=(get(k.data)-get(k.relative_key.data))*k.value
names=('l-cheek-volume-incr','r-cheek-volume-incr','mouth-upperlip-volume-decr','mouth-lowerlip-volume-decr','mouth-scale-horiz-decr','nose-point-width-decr','nose-width2-decr','nose-scale-horiz-decr')
for s in names:
 k=ks['Native face • '+s];d=get(k.data)-get(k.relative_key.data);q=np.linalg.norm(d,axis=1)>1e-6
 print(s,int(q.sum()),'max mm',np.linalg.norm(d,axis=1).max()*1000,'bbox mm',P[q].min(0)*1000,P[q].max(0)*1000,'axis ranges mm',d[q].min(0)*1000,d[q].max(0)*1000)
for s in ['V241 • anatomic malar and submalar transition','V257 • reversible malar and mandibular contour']:
 k=ks[s];d=get(k.data)-get(k.relative_key.data);q=np.linalg.norm(d,axis=1)>1e-6
 print(s,int(q.sum()),'max mm',np.linalg.norm(d,axis=1).max()*1000,'bbox mm',P[q].min(0)*1000,P[q].max(0)*1000,'axis ranges mm',d[q].min(0)*1000,d[q].max(0)*1000)
