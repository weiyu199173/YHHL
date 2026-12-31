import bpy,json,os,math,hashlib,struct
from pathlib import Path
from mathutils import Vector
R=Path.cwd();ver=os.environ['RL_VERSION'];bpy.ops.wm.open_mainfile(filepath=str(R/f'recovered-master-v{ver}.blend'))
parts={(s,k):bpy.data.objects['V244 native isolated '+s+' '+k]for s in ['L','R']for k in ['inner globe','outer cornea']}
# Real temporary gaze pivot experiment. Never save altered pose to master.
tests={}
for s in ['L','R']:
 eye=parts[s,'inner globe'];cor=parts[s,'outer cornea'];other=parts['L' if s=='R' else 'R','outer cornea'];assert cor.parent==eye
 old=eye.rotation_euler.copy();baseline=cor.matrix_world.copy();otherbase=other.matrix_world.copy()
 eye.rotation_euler.z+=math.radians(9);bpy.context.view_layer.update()
 moved=(cor.matrix_world.to_3x3()-baseline.to_3x3())
 # compare actual world position of off-center vertex for meaningful movement.
 v=cor.data.vertices[0].co;motion=(cor.matrix_world@v-baseline@v).length
 othererr=max(abs(a-b)for x,y in zip(other.matrix_world,otherbase)for a,b in zip(x,y))
 eye.rotation_euler=old;bpy.context.view_layer.update();err=max(abs(a-b)for x,y in zip(cor.matrix_world,baseline)for a,b in zip(x,y))
 assert motion>.0001 and othererr<1e-7 and err<1e-7,(s,motion,othererr,err)
 tests[s]={'nine_degree_actual_cornea_vertex_motion_m':motion,'opposite_eye_transform_error':othererr,'restored_cornea_transform_error':err}
# Export actual native geometry and hierarchy with standard glTF PBR proxy for materials.
# Full Blender master is authoritative for actual complex shader and material layer rendering.
inner=bpy.data.materials.new('V'+ver+' GLB native atlas geometry proof');inner.use_nodes=True;n=inner.node_tree.nodes;p=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images['brown_eye.png'];inner.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.27
cornea=bpy.data.materials.new('V'+ver+' GLB clear optical layer proxy');cornea.use_nodes=True;p=cornea.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(1,1,1,1);p.inputs['Transmission Weight'].default_value=1.;p.inputs['Roughness'].default_value=.04;p.inputs['IOR'].default_value=1.336
for (_,k),o in parts.items():o.data.materials[0]=inner if k=='inner globe' else cornea
bpy.ops.object.select_all(action='DESELECT')
for o in parts.values():o.select_set(True)
bpy.context.view_layer.objects.active=parts['L','inner globe']
out=R/f'eye-layer-interchange-v{ver}.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT')
with out.open('rb')as f:
 assert f.read(4)==b'glTF';f.read(8);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
assert len(j['meshes'])==4 and any('KHR_materials_transmission' in m.get('extensions',{}) for m in j['materials'])
bpy.ops.import_scene.gltf(filepath=str(out));sel=[x for x in bpy.context.selected_objects if x.type=='MESH'];assert len(sel)==4
hierarchy=[]
for o in sel:
 if 'outer cornea' in o.name:
  assert o.parent and 'inner globe' in o.parent.name
  hierarchy.append([o.name,o.parent.name])
assert len(hierarchy)==2
info={'actual_master':ver,'actual_native_parts_exported':len(parts),'actual_imported_eye_meshes':len(sel),'actual_reimported_cornea_parent_pairs':hierarchy,'actual_gaze_probe':tests,'actual_standard_glTF_transmission_extension':True,'actual_glb_byte_count':out.stat().st_size,'actual_glb_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'native geometry, UV, hierarchy and standard PBR proxy; not full complex Cycles material or full expression rig; temporary gaze not saved'}
(R/f'eye-layer-interchange-study-v{ver}.json').write_text(json.dumps(info,indent=2));print(info)
