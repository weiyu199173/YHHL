import bpy,json
from pathlib import Path
hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
a={}
for o in hair.all_objects:
 if o.type=='MESH' and not o.hide_render and any(x in o.name for x in ('separated swept forehead lock','independently swept asymmetric wave','V151 asymmetric sculpted temple loose lock')):
  assert not o.data.shape_keys
  a[o.name]=[tuple(v.co) for v in o.data.vertices]
assert len(a)==11
Path('original-forelock-bases-v232.json').write_text(json.dumps(a))
