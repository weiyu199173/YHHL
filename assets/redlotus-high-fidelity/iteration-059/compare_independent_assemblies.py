import bpy,hashlib,json,os,struct
from pathlib import Path
R=Path.cwd();ver=os.environ['RL_VERSION'];c=bpy.data.collections['RED LOTUS • editable character'];body=bpy.data.objects['Continuous organic body and flexible suit']
result={}
for o in sorted(c.all_objects,key=lambda x:x.name):
 if o==body:continue
 h=hashlib.sha256();h.update(o.name.encode());h.update(struct.pack('<16f',*(f for r in o.matrix_world for f in r)))
 for m in o.data.materials:h.update((m.name if m else '').encode())
 if o.type=='MESH':
  n=len(o.data.vertices);h.update(struct.pack('<I',n))
  import array
  buf=array.array('f',[0.])* (n*3);o.data.vertices.foreach_get('co',buf);h.update(buf.tobytes())
  if o.data.shape_keys:
   for k in o.data.shape_keys.key_blocks:
    h.update(k.name.encode());h.update(struct.pack('<f',k.value));buf=array.array('f',[0.])*(len(k.data)*3);k.data.foreach_get('co',buf);h.update(buf.tobytes())
 elif o.type=='CURVE':
  h.update(struct.pack('<fII',o.data.bevel_depth,o.data.bevel_resolution,o.data.resolution_u))
  for s in o.data.splines:
   h.update(s.type.encode())
   for p in (s.bezier_points if s.type=='BEZIER' else s.points):
    if s.type=='BEZIER':h.update(struct.pack('<9f',*p.co,*p.handle_left,*p.handle_right))
    else:h.update(struct.pack('<4f',*p.co))
    h.update(struct.pack('<f',p.radius))
  if o.data.shape_keys:
   for k in o.data.shape_keys.key_blocks:
    h.update(k.name.encode());h.update(struct.pack('<f',k.value))
    for p in k.data:h.update(struct.pack('<%df'%len(p.co),*p.co))
 result[o.name]=h.hexdigest()
res={'actual_source':ver,'actual_visible_independent_objects':len(result),'hash_by_object':result,'actual_body_keys':len(body.data.shape_keys.key_blocks)-1}
(R/f'assembly-fingerprint-v{ver}.json').write_text(json.dumps(res,indent=2));print('FINGERPRINTS',len(result))
