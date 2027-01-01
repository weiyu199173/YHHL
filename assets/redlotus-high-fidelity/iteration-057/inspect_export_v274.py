import bpy,json,hashlib,struct
from pathlib import Path
R=Path.cwd();p=R/'baked-skin-interchange-v274.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
objs=[x for x in bpy.context.scene.objects if x.type=='MESH'];assert len(objs)==1;o=objs[0];assert len(o.data.shape_keys.key_blocks)-1==49 and len(o.data.uv_layers)==1
nt=o.data.materials[0].node_tree;bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
def trace(s,seen=None):
 if seen is None:seen=set()
 for l in s.links:
  n=l.from_node
  if n.name in seen:continue
  seen.add(n.name)
  if n.type=='TEX_IMAGE':return n.image
  for i in n.inputs:
   r=trace(i,seen)
   if r:return r
 return None
c=trace(bs.inputs['Base Color']);r=trace(bs.inputs['Roughness']);assert c is not None and r is not None and c!=r
res={'fresh_empty_scene_GLB_reimport':True,'morphs':len(o.data.shape_keys.key_blocks)-1,'uv_layers':len(o.data.uv_layers),'base_color_image':c.name,'roughness_image':r.name,'base_color_image_size':list(c.size),'roughness_image_size':list(r.size),'base_color_space':c.colorspace_settings.name,'roughness_space':r.colorspace_settings.name,'glb_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
assert res['base_color_image_size']==res['roughness_image_size']==[1024,1024]
(R/'fresh-export-reimport-v274.json').write_text(json.dumps(res,indent=2));print(res)
