import bpy,json,hashlib
from pathlib import Path
R=Path.cwd();f=next(R.glob('official-bundle/*/*.blend'));bpy.ops.wm.open_mainfile(filepath=str(f))
data={'source':str(f.name),'source_bytes':f.stat().st_size,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'blender':bpy.app.version_string,'collections':[],'assets':[]}
for c in bpy.data.collections:
 if c.asset_data or any(q in c.name.lower() for q in ('head','female','eye','realistic')):
  data['collections'].append({'name':c.name,'asset':bool(c.asset_data),'objects':[(o.name,o.type,len(o.data.vertices)if o.type=='MESH'else None)for o in c.all_objects]})
for o in bpy.data.objects:
 if o.asset_data or any(q in o.name.lower()for q in ('head','female','eye','realistic','jaw')):
  row={'name':o.name,'type':o.type,'asset':bool(o.asset_data),'children':[x.name for x in o.children],'dimensions':list(o.dimensions),'matrix':[[float(q)for q in row]for row in o.matrix_world],'data':o.data.name if o.data else None,'materials':[m.name for m in o.data.materials]if o.type=='MESH'else [],'modifiers':[(x.name,x.type)for x in o.modifiers]}
  if o.type=='MESH':row.update({'vertices':len(o.data.vertices),'polygons':len(o.data.polygons),'uv_layers':[x.name for x in o.data.uv_layers],'shape_keys':len(o.data.shape_keys.key_blocks)if o.data.shape_keys else 0})
  data['assets'].append(row)
(R/'official-head-assets-inventory.json').write_text(json.dumps(data,indent=2));print(json.dumps({'source_sha256':data['source_sha256'],'assets':[{k:x[k]for k in ('name','type','asset','vertices','polygons','uv_layers','shape_keys')if k in x}for x in data['assets']]},indent=2))
