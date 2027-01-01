"""Actual Cycles emission bake of native UV head-subset material response, diagnostic not final runtime atlas."""
import bpy,os,json,hashlib,statistics as st
from pathlib import Path
R=Path.cwd();ver=os.environ.get('RL_VERSION','274');bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
s=bpy.context.scene;body=bpy.data.objects['Continuous organic body and flexible suit'];dg=bpy.context.evaluated_depsgraph_get();eo=body.evaluated_get(dg);em=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
sel=[p for p in em.polygons if p.material_index==1 and all((body.matrix_world@em.vertices[i].co).z>.035 for i in p.vertices)]
ids=sorted({i for p in sel for i in p.vertices});remap={i:j for j,i in enumerate(ids)}
me=bpy.data.meshes.new(f'V{ver} actual evaluated skin UV diagnostic');me.from_pydata([em.vertices[i].co for i in ids],[],[tuple(remap[i]for i in p.vertices)for p in sel]);me.update()
ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);ob.matrix_world=body.matrix_world.copy()
uv=me.uv_layers.new(name='NativeUV')
for p,q in zip(me.polygons,sel):
 for dst,src in zip(p.loop_indices,q.loop_indices):uv.data[dst].uv=em.uv_layers['NativeUV'].data[src].uv
 p.use_smooth=True
attrs=[]
for a in em.color_attributes:
 assert a.domain=='POINT',a.domain
 q=me.color_attributes.new(name=a.name,type=a.data_type,domain='POINT')
 for j,i in enumerate(ids):q.data[j].color=a.data[i].color
 attrs.append(a.name)
eo.to_mesh_clear()
ma=body.data.materials[1].copy();ma.name='Temporary material response diagnostic';me.materials.append(ma)
for o in list(s.objects):
 if o!=ob:o.hide_render=True
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.device='CPU';s.cycles.use_denoising=False
s.render.bake.margin=4;s.render.bake.use_clear=True;s.render.bake.use_selected_to_active=False
t=ma.node_tree;n=t.nodes;l=t.links;p=n['Principled BSDF'];out=n['Material Output'];base=p.inputs['Base Color'].links[0].from_socket;rough=p.inputs['Roughness'].links[0].from_socket
e=n.new('ShaderNodeEmission');l.new(e.outputs['Emission'],out.inputs['Surface']);tex=n.new('ShaderNodeTexImage')
def normalized(src,den,label):
 q=n.new('ShaderNodeMath');q.operation='DIVIDE';q.label=label;l.new(src,q.inputs[0]);q.inputs[1].default_value=den;return q.outputs[0]
c=n.new('ShaderNodeCombineColor');c.mode='RGB';l.new(normalized(p.inputs['Subsurface Scale'].links[0].from_socket,.0032,'SSS scale relative to 3.2mm'),c.inputs['Red']);l.new(normalized(p.inputs['Subsurface Weight'].links[0].from_socket,.16,'SSS weight relative to .16'),c.inputs['Green']);l.new(rough,c.inputs['Blue'])
results={}
for name,src,space in [('basecolor',base,'sRGB'),('roughness',rough,'Non-Color'),('specular',p.inputs['Specular IOR Level'].links[0].from_socket,'Non-Color')]:
 im=bpy.data.images.new(f'V{ver} actual {name} UV response',width=1024,height=1024,alpha=True,float_buffer=False);im.colorspace_settings.name=space
 tex.image=im
 for node in n:node.select=False
 tex.select=True;n.active=tex
 l.new(src,e.inputs['Color'])
 bpy.ops.object.bake(type='EMIT')
 path=R/f'v{ver}-skin-{name}-uv-diagnostic.png';im.filepath_raw=str(path);im.file_format='PNG';im.save();results[name]={'file':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'colorspace':space}
result={'actual_master':ver,'actual_evaluated_skin_head_vertices':len(ids),'actual_evaluated_skin_head_polygons':len(sel),'native_uv':'NativeUV','copied_actual_color_attributes':attrs,'resolution':[1024,1024],'samples':8,'actual_cycles_emission_bakes':results,'optical_rgb_channels_not_baked':['subsurface_scale_m / .0032','subsurface_weight / .16'],'scope':'diagnostic evaluated head basecolor and scalar roughness/specularity UV only, no private source images, not final PBR atlas; no change saved to master'}
(R/f'skin-uv-response-study-v{ver}.json').write_text(json.dumps(result,indent=2));print(result)
