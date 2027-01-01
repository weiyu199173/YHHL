"""Actual eye geometry and baked inner iris color interchange; independent cornea alpha approximation.
Does not mutate packed master. This is not a claim of Blender shader equivalence."""
import bpy,json,hashlib,struct,os
from pathlib import Path
R=Path.cwd();ver=os.environ.get('RL_VERSION','268')
bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
char=bpy.data.collections['RED LOTUS • editable character']
orig=[o for o in char.all_objects if o.name.startswith('V244 native isolated')];assert len(orig)==4
dg=bpy.context.evaluated_depsgraph_get()
scene=bpy.data.scenes.new('Eye interchange isolated native geometry')
bpy.context.window.scene=scene
pairs={}
for k,o in enumerate(sorted(orig,key=lambda o:o.name)):
 m=o.data.copy();q=bpy.data.objects.new(f'V{ver}_eye_{k:02d}',m);scene.collection.objects.link(q);q.matrix_world=o.matrix_world.copy();pairs[q.name]=(o.name,q)
# Set copied original iris shader's genuine base color output into an emission for bake.
mat=next(q.data.materials[0] for _,q in pairs.values() if 'inner' in _).copy()
n=mat.node_tree.nodes;l=mat.node_tree.links;p=n['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket;out=n['Material Output']
e=n.new('ShaderNodeEmission');l.new(src,e.inputs[0]);l.new(e.outputs[0],out.inputs['Surface'])
im=bpy.data.images.new(f'V{ver}_actual_iris_bake',width=1024,height=1024,alpha=False)
im.colorspace_settings.name='sRGB'
tex=n.new('ShaderNodeTexImage');tex.image=im;n.active=tex
inners=[q for old,q in pairs.values() if 'inner' in old]
for q in inners:q.data.materials[0]=mat
scene.render.engine='CYCLES';scene.cycles.samples=1;scene.cycles.use_denoising=False
scene.render.bake.margin=4;scene.render.bake.use_clear=True
for o in scene.objects:o.select_set(False)
for q in inners:q.select_set(True)
bpy.context.view_layer.objects.active=inners[0]
bpy.ops.object.bake(type='EMIT')
im.filepath_raw=str(R/f'v{ver}-actual-iris-basecolor-uv.png');im.file_format='PNG';im.save();im.pack()
# New simple glTF-compatible materials: real baked color plus approximated corneal alpha shell.
baked=bpy.data.materials.new('Actual baked iris color');baked.use_nodes=True;bt=baked.node_tree;bs=bt.nodes['Principled BSDF'];tx=bt.nodes.new('ShaderNodeTexImage');tx.image=im;bt.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.35;bs.inputs['Specular IOR Level'].default_value=.012;bs.inputs['IOR'].default_value=1.39
cx=bpy.data.materials.new('Approximate transparent cornea for interchange');cx.use_nodes=True;cs=cx.node_tree.nodes['Principled BSDF'];cs.inputs['Base Color'].default_value=(1,1,1,1);cs.inputs['Alpha'].default_value=.06;cs.inputs['Roughness'].default_value=.20;cs.inputs['IOR'].default_value=1.376
cx.surface_render_method='BLENDED'
for old,q in pairs.values():q.data.materials[0]=baked if 'inner' in old else cx
def bounds(o):
 v=[o.matrix_world@p.co for p in o.data.vertices];return [[min(p[i]for p in v)for i in range(3)],[max(p[i]for p in v)for i in range(3)]]
ref={name:{'native_object':old,'vertices':len(q.data.vertices),'faces':len(q.data.polygons),'bbox':bounds(q),'UV':list(q.data.uv_layers.keys())} for name,(old,q) in pairs.items()}
if ver=='267':print('baseline bake only');raise SystemExit(0)
for old_scene in list(bpy.data.scenes):
 if old_scene != scene:bpy.data.scenes.remove(old_scene)
for o in scene.objects:o.select_set(True)
bpy.context.view_layer.objects.active=inners[0]
out=R/'eye-interchange-v268.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);length,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(length))
assert len(j['meshes'])==4 and len(j['images'])==1
bpy.ops.import_scene.gltf(filepath=str(out))
sel=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(sel)==4
for o in sel:
 name=o.name.split('.')[0];r=ref[name];bb=bounds(o);err=max(abs(a-b)for aa,bb2 in zip(bb,r['bbox'])for a,b in zip(aa,bb2));assert err<1e-5 and len(o.data.uv_layers)>0
 r['actual_reimported_vertices']=len(o.data.vertices);r['actual_reimported_bbox_error_m']=err;r['actual_reimported_uv_layers']=list(o.data.uv_layers.keys())
report={'actual_exported_mesh_objects':4,'actual_reimported_mesh_objects':len(sel),'embedded_actual_baked_iris_color_images':len(j['images']),'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'objects':ref,'scope':'actual native eye geometry + real shader basecolor UV bake; cornea approximate transparent blend, not identical Blender multilobe shader or finalized facial rig'}
(R/'eye-interchange-study-v268.json').write_text(json.dumps(report,indent=2));print(report)
