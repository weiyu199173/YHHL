import bpy,numpy as np,math,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path.cwd()/'fit-010';data=np.load(D/'V285-gnm-12-neutral-identities.npz');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def mat(name,color,rough=.48,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m,p
skin,p=mat('Neutral clay complexion — synthetic',(0.51,.35,.285),.50);p.inputs['Subsurface Weight'].default_value=.08;p.inputs['Subsurface Scale'].default_value=.002
vc=skin.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Synthetic region pigment'; skin.node_tree.links.new(vc.outputs['Color'],p.inputs['Base Color'])
sclera,p=mat('Sclera',(.72,.65,.52),.27)
iris,p=mat('Iris chestnut',(.057,.029,.014),.34)
pupil,p=mat('Pupil',(.006,.005,.004),.25)
cornea=bpy.data.materials.new('Cornea — transparent optical preview');cornea.use_nodes=True;n=cornea.node_tree.nodes;n.clear();out=n.new('ShaderNodeOutputMaterial');trans=n.new('ShaderNodeBsdfTransparent');gloss=n.new('ShaderNodeBsdfGlossy');gloss.inputs['Roughness'].default_value=.10;gloss.inputs['Color'].default_value=(.88,.90,.92,1);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.13;l=cornea.node_tree.links;l.new(trans.outputs[0],mx.inputs[1]);l.new(gloss.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
teeth,p=mat('Teeth',(.74,.65,.50),.35);gums,p=mat('Gingiva and tongue',(.28,.08,.065),.40)
mats=[skin,sclera,iris,pupil,cornea,teeth,gums]
q=data['quads'];uv=data['quad_uvs_udim'];tiles=data['quad_udim_tiles'];nverts=data['vertices'].shape[1]
isgroup={}
for k in ['skin','upper_lip','lower_lip','scleras','irises','pupils','teeth','gums','tongue','left_cheek_region','right_cheek_region','left_orbital_region','right_orbital_region']:
 mask=np.zeros(nverts,bool);mask[data['group_'+k]]=True;isgroup[k]=mask
ids=np.zeros(len(q),np.int32);ids[np.isin(tiles,[1002,1004])]=1;ids[np.isin(tiles,[1003,1005])]=4;ids[tiles==1006]=5;ids[tiles==1007]=6
for k,i in [('irises',2),('pupils',3),('gums',6)]:
 ids[isgroup[k][q].sum(1)>=3]=i
base=np.tile([.51,.35,.285,1.],(nverts,1))
for k,color,weight in [('left_cheek_region',[.53,.28,.23,1],.16),('right_cheek_region',[.53,.28,.23,1],.16),('upper_lip',[.31,.095,.073,1],.71),('lower_lip',[.37,.13,.105,1],.72)]:
 mask=isgroup[k];base[mask]=base[mask]*(1-weight)+np.array(color)*weight
# render in a single physical 4×3 grid; all cameras/head transforms equal apart from spacing.
obs=[];proof=[]
for i,v in enumerate(data['vertices']):
 a=np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32)
 m=bpy.data.meshes.new(f'GNM synthetic identity {i+1:02d}');m.from_pydata(a,[],q.tolist());m.update()
 for mat0 in mats:m.materials.append(mat0)
 m.polygons.foreach_set('material_index',ids);m.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
 ul=m.uv_layers.new(name='GNM official UDIM');ul.data.foreach_set('uv',uv.astype(np.float32).ravel())
 col=m.color_attributes.new(name='Synthetic region pigment',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color',base.astype(np.float32).ravel())
 ob=bpy.data.objects.new(f'V285 GNM identity {i+1:02d}',m);s.collection.objects.link(ob)
 for n in ['skin','skin_exterior','eyes','left_eye','right_eye','upper_teeth_and_gums','lower_teeth_and_gums','tongue','ears']:
  vg=ob.vertex_groups.new(name=n);vg.add(data['group_'+n].tolist(),1.0,'REPLACE')
 center=(a.min(0)+a.max(0))/2;ob.location=Vector(((i%4-1.5)*.295,0,-(i//4-1)*.38))-Vector((center[0],0,center[2]));obs.append(ob)
 proof.append({'identity':i+1,'vertices':len(m.vertices),'quads':len(m.polygons),'source_coords_sha256':hashlib.sha256(v.tobytes()).hexdigest(),'transformed_coords_sha256':hashlib.sha256(a.tobytes()).hexdigest(),'uv_loops':len(ul.data)})
# setup clean real portrait lighting
world=bpy.data.worlds.new('Neutral charcoal background');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.145,.16,1);world.node_tree.nodes['Background'].inputs[1].default_value=.36;s.world=world
def light(name,pos,power,size):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
light('Soft frontal key',(-.7,-1.8,1.8),350,1.6);light('Broad fill',(1.2,-1.4,.30),160,1.7);light('Rim',(0,.8,1.1),220,1.25)
c=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review'));s.collection.objects.link(c);s.camera=c;c.location=(0,-4,0);c.rotation_euler=(Vector((0,0,0))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=1.24
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=1600;s.render.resolution_y=1500;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(D/'V285-12-GNM-neutral-synthetic-front.png');bpy.ops.render.render(write_still=True)
s.render.filepath='//render/';bpy.context.preferences.filepaths.save_version=0
f=D/'V285-gnm-independent-12-editable-heads.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
json.dump({'source':'Google GNM Head official v4, no reference fitting, actual seeded synthetic identities','vertex_groups':True,'source_licenses':'Apache-2.0','samples':proof,'packed_images':0,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()},open(D/'V285-native-proof.json','w'),indent=2)
print('ALL_DONE',flush=True)
