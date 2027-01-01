import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();p=next(R.glob('official-bundle/*/*.blend'));bpy.ops.wm.open_mainfile(filepath=str(p))
for n in ('License','README'):
 t=bpy.data.texts.get(n)
 if t:(R/f'OFFICIAL-ASSET-{n.upper()}.txt').write_text(t.as_string())
print([(t.name,len(t.as_string()))for t in bpy.data.texts])
