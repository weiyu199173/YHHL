"""Same export settings, actual native head + eye glTF accessor bytes compare, ignoring names/materials."""
import json,struct,hashlib
from pathlib import Path
R=Path.cwd()
def glb(p):
 b=p.read_bytes();magic,version,length=struct.unpack_from('<4sII',b);assert magic==b'glTF' and version==2 and length==len(b)
 n,k=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+n]);q=20+n;nb,k=struct.unpack_from('<II',b,q);return j,b[q+8:q+8+nb]
def acc(j,b,i):
 import numpy as np
 a=j['accessors'][i];dt=np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]);n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];size=dt.itemsize*n
 vals=np.zeros((a['count'],n),dtype=dt)
 if 'bufferView'in a:
  v=j['bufferViews'][a['bufferView']];start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size)
  vals[:]=np.ndarray(shape=vals.shape,dtype=dt,buffer=b,offset=start,strides=(stride,dt.itemsize))
 if 'sparse'in a:
  sp=a['sparse'];ix=sp['indices'];vd=sp['values'];idtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4'}[ix['componentType']]);iv=j['bufferViews'][ix['bufferView']];vv=j['bufferViews'][vd['bufferView']]
  indices=np.frombuffer(b,dtype=idtype,count=sp['count'],offset=iv.get('byteOffset',0)+ix.get('byteOffset',0))
  sv=np.frombuffer(b,dtype=dt,count=sp['count']*n,offset=vv.get('byteOffset',0)+vd.get('byteOffset',0)).reshape(-1,n)
  vals[indices]=sv
 return {'count':a['count'],'type':a['type'],'componentType':a['componentType'],'decoded_sha256':hashlib.sha256(vals.tobytes()).hexdigest()}
def extract(path):
 j,b=glb(path);data={}
 for i,m in enumerate(j['meshes']):
  p=[]
  for x in m['primitives']:
   d={k:acc(j,b,v) for k,v in x['attributes'].items()}
   d['indices']=acc(j,b,x['indices'])
   d['targets']=[{k:acc(j,b,v) for k,v in t.items()} for t in x.get('targets',[])]
   p.append(d)
  # Names unchanged for native eyes; head one mesh only.
  data[str(i)]=p
 return data
res={}
for n in ('native-head-interchange','eye-layer-interchange'):
 a=extract(R/f'{n}-v247.glb');b=extract(R/f'{n}-v250.glb');res[n]={'actual_meshes':len(a),'actual_accessor_geometry_equal':a==b,'baseline':a,'candidate':b}
print({n:{k:v for k,v in q.items() if k not in ('baseline','candidate')} for n,q in res.items()})
(R/'interchange-geometry-comparison-v250.json').write_text(json.dumps(res,indent=2))
