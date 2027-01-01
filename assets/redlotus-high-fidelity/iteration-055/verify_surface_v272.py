"""Independent source roundtrip validates an extra shape key only."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
R=Path.cwd()
def sha(data,attr,w,dtype=np.float32):
 v=np.empty(len(data)*w,dtype=dtype);data.foreach_get(attr,v);return hashlib.sha256(v.tobytes()).hexdigest()
def snap(ver):
 bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
 o=bpy.data.objects['Continuous organic body and flexible suit'];m=o.data
 d=dict(verts=sha(m.vertices,'co',3),edges=sha(m.edges,'vertices',2,np.int32),loop=sha(m.loops,'vertex_index',1,np.int32),uv=sha(m.uv_layers['NativeUV'].data,'uv',2),materials=sha(m.polygons,'material_index',1,np.int32),material_names=[x.name for x in m.materials],attrs={a.name:sha(a.data,'color',4) for a in m.color_attributes},keys={k.name:(sha(k.data,'co',3),k.value,k.relative_key.name) for k in m.shape_keys.key_blocks},matrix=[list(x)for x in o.matrix_world])
 return d
x=snap('271');y=snap('272');kd=y.pop('keys');kx=x.pop('keys');assert x==y and all(kd[k]==v for k,v in kx.items())
assert set(kd)-set(kx)=={'V272 • reversible soft submental and mandibular contour'}
(R/'surface-invariant-v272.json').write_text(json.dumps({'old_native_surface_equal':True,'old_shape_keys_equal':len(kx)-1,'new_keys':{k:v for k,v in kd.items()if k not in kx},'native_surface_hashes':x},indent=2))
