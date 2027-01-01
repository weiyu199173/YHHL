"""Add real root-aligned UV/tangent surfaces to actual existing cap and swept locks.
Geometry, independent fiber curves and facial morphs remain untouched.
All packed textures are original deterministic numerical maps, no image inputs."""
import bpy,numpy as np,math,json,hashlib
from pathlib import Path
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v263.blend'))
data=json.load(open('directional-map-provenance-v264.json'));families=data['families'];hair=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers']
UV='V264 longitudinal groom UV'
prefixes={'V17 true fitted':('cap',0),'V91 anatomically fitted':('cap',0),'V52 contoured':('ribbon',11),'V67 actual outer':('ribbon',9),'V165 independent rear':('closed',16),'V25 high gathered':('closed',16)}
targets=[]
for o in hair.all_objects:
 if o.type=='MESH' and any(o.name.startswith(s) for s in prefixes):targets.append(o)
assert len(targets)==34,len(targets)
def img(info,space):
 p=R/'maps-v264'/info['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256']
 i=bpy.data.images.get(info['file'])
 if i is None:
  i=bpy.data.images.load(str(p),check_existing=True);i.name=info['file'];i.colorspace_settings.name=space;i.pack();i.filepath='//textures/'+i.name
 assert i.packed_file and hashlib.sha256(i.packed_file.data).hexdigest()==info['sha256']
 return i
mats={}
for name,info in families.items():
 m=bpy.data.materials[name].copy();m.name='V264 groom aligned | '+name
 nt=m.node_tree;n=next(i for i in nt.nodes if i.type=='BSDF_PRINCIPLED')
 uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=UV;uv.name='Native longitudinal groom map'
 color=nt.nodes.new('ShaderNodeTexImage');color.image=img(info['albedo'],'sRGB');color.extension='REPEAT';color.label='Original procedural dark auburn strand variation'
 norm=nt.nodes.new('ShaderNodeTexImage');norm.image=img(info['normal'],'Non-Color');norm.extension='REPEAT';norm.label='Original directional tangent-space micro normal'
 mapn=nt.nodes.new('ShaderNodeNormalMap');mapn.space='TANGENT';mapn.uv_map=UV;mapn.inputs['Strength'].default_value=info['normal_strength']
 tangent=nt.nodes.new('ShaderNodeTangent');tangent.direction_type='UV_MAP';tangent.uv_map=UV
 nt.links.new(uv.outputs['UV'],color.inputs['Vector']);nt.links.new(uv.outputs['UV'],norm.inputs['Vector']);nt.links.new(color.outputs['Color'],n.inputs['Base Color']);nt.links.new(norm.outputs['Color'],mapn.inputs['Color']);nt.links.new(mapn.outputs['Normal'],n.inputs['Normal']);nt.links.new(tangent.outputs[0],n.inputs['Tangent'])
 n.inputs['Roughness'].default_value=info['target_roughness'];n.inputs['Specular IOR Level'].default_value=info['target_specular'];n.inputs['Anisotropic Rotation'].default_value=.25
 n.inputs['Coat Weight'].default_value=0.
 m.diffuse_color=tuple(info['source_material']['color'])
 mats[name]=m
def cap_uv(p):
 # Fit the angular coordinates around the actual high gathered rear root,
 # using one shared ellipsoidal field on both overlapping scalp/nape surfaces.
 center=np.array([0.,-.010,.191]);scale=np.array([.086,.092,.091])
 gather=np.array([0.,.064,.264]);pole=(gather-center)/scale;pole/=np.linalg.norm(pole)
 b1=np.cross(pole,[1,0,0]);b1/=np.linalg.norm(b1);b2=np.cross(pole,b1)
 q=(p-center)/scale;q/=np.linalg.norm(q,axis=1,keepdims=True)
 u=np.mod(np.arctan2(q@b2,q@b1)/(2*np.pi),1)
 v=np.arccos(np.clip(q@pole,-1,1))/np.pi
 field=(pole[None,:]-(q@pole)[:,None]*q)*scale
 return np.stack([u,v],axis=1),field
reports=[]
for o in sorted(targets,key=lambda o:o.name):
 kind,K=next(v for k,v in prefixes.items()if o.name.startswith(k));m=o.data
 assert not m.uv_layers and len(m.materials)==1 and m.materials[0].name in mats and m.users==1
 p=np.array([list(o.matrix_world@v.co)for v in m.vertices])
 if kind=='cap':
  U,field=cap_uv(p);closed=True;nr=0;end_faces=[]
 else:
  assert len(p)%K==0,(o.name,len(p),K)
  nr=len(p)//K;Q=p.reshape(nr,K,3);C=Q.mean(axis=1);length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];v=length/length[-1]
  closed=kind=='closed'
  j=np.arange(K,dtype=float)/(K if closed else K-1)
  # Per-object offset avoids perfectly repeated colors between adjacent locks; periodic texture u.
  phase=(sum(o.name.encode())%71)/71.
  U=np.column_stack([np.tile(j+phase,nr),np.repeat(v,K)])
  field=np.repeat(np.gradient(C,axis=0),K,axis=0);end_faces=[]
 uv=m.uv_layers.new(name=UV);m.uv_layers.active=uv;uv.active_render=True
 vals=np.empty((len(m.loops),2),np.float32);seam=0
 for poly in m.polygons:
  vi=np.array(poly.vertices);uvs=U[vi].copy()
  if kind=='closed' and len(set(vi//K))==1 and len(vi)>3:
   # End caps use nondegenerate local disk UVs. Side ring strips use continuous UV.
   ang=(vi%K)*2*np.pi/K;uvs=np.column_stack([.5+.018*np.cos(ang),.5+.018*np.sin(ang)]);end_faces.append(poly.index)
  elif closed and np.ptp(uvs[:,0])>.55 and len(vi)<10:
   uvs[uvs[:,0]<np.max(uvs[:,0])-.5,0]+=1;seam+=1
  vals[np.array(poly.loop_indices)]=uvs
 uv.data.foreach_set('uv',vals.ravel());m.update()
 # Blender's tangent evaluator requires triangles/quads. End-cap n-gons
 # are triangulated ONLY in a disposable copy to test real tangent space.
 # The editable native source and topology stay exactly as before.
 import bmesh
 mc=m.copy();bm=bmesh.new();bm.from_mesh(mc)
 fs=[f for f in bm.faces if len(f.verts)>4]
 if fs:bmesh.ops.triangulate(bm,faces=fs)
 bm.to_mesh(mc);bm.free();mc.update()
 assert len(mc.vertices)==len(m.vertices)
 assert all((a.co-b.co).length<1e-8 for a,b in zip(mc.vertices,m.vertices))
 mc.calc_tangents(uvmap=UV)
 # Measure actual Blender tangent basis projected onto the intended flow direction.
 M=np.array(o.matrix_world.to_3x3(),float);N=np.linalg.inv(M).T
 cos=[];finite=0
 for poly in mc.polygons:
  if kind=='closed' and len(set(np.array(poly.vertices)//K))==1:continue
  for li in poly.loop_indices:
   l=mc.loops[li];normal=N@np.array(mc.corner_normals[li].vector);normal/=max(np.linalg.norm(normal),1e-8)
   t=M@np.array(l.tangent);b=np.cross(normal,t)*l.bitangent_sign;bl=np.linalg.norm(b)
   f=field[l.vertex_index];f=f-normal*np.dot(normal,f);fl=np.linalg.norm(f)
   if fl>1e-8 and bl>1e-8:
    cos.append(abs(np.dot(b/bl,f/fl)));finite+=1
 old=m.materials[0].name;m.materials[0]=mats[old]
 reports.append({'object':o.name,'source_material':old,'new_material':m.materials[0].name,'uv_loops':len(m.loops),'uv_sha256':hashlib.sha256(vals.tobytes()).hexdigest(),'mapped_kind':kind,'source_rings':nr,'seam_polygons':seam,'end_cap_island_count':len(end_faces),'actual_uv_tangent_valid_samples':finite,'absolute_longitudinal_bitangent_alignment_percentiles':np.percentile(cos,[0,5,50,95,100]).tolist()})
 mc.free_tangents();bpy.data.meshes.remove(mc)
res={'baseline':'V263','candidate':'V264','actual_new_mapped_meshes':len(reports),'actual_new_uv_loops':sum(x['uv_loops']for x in reports),'actual_tangent_samples':sum(x['actual_uv_tangent_valid_samples']for x in reports),'actual_target_meshes':reports,'original_procedural_packed_texture_count':8,'new_isolated_materials':len(mats),'unchanged_geometry_required':True,'scope':'directional cap and existing swept lock/ridge native UV, tangent, original albedo/normal maps; no geometry shifts, no reference pixels'}
(R/'directional-surface-study-v264.json').write_text(json.dumps(res,indent=2));print({k:v for k,v in res.items()if k!='actual_target_meshes'},flush=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v264.blend'),compress=True)
