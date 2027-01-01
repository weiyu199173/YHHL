"""Generate actual independent A baseline and fitted editable model, same cameras.
No old geometry, reference textures, or private target annotations in blend."""
import bpy,math,json,numpy as np,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import os
R=Path.cwd();D=R/os.environ.get('FIT_DIR','fit-002b')
bpy.ops.wm.open_mainfile(filepath=str(R/'neutral-head-bases-independent-scenes.blend'))
old=bpy.data.scenes['A_female_base | source-only baseline'];bpy.context.window.scene=old
for sc in list(bpy.data.scenes):
 if sc!=old:bpy.data.scenes.remove(sc)
# A-only scene duplicates, independently selectable model geometry.
old.name='A00 | new female source (unfitted)'
base=next(o for o in old.objects if 'neutral head subset' in o.name)
base.name='A00 neutral source head'
eye0=[o for o in old.objects if 'eye.' in o.name]
fit=bpy.data.scenes.new('A01 | constrained multiview fitted head')
fit.world=old.world
for s in [old,fit]:
 s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False
 s.render.resolution_x=640;s.render.resolution_y=720;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='AgX'
for o in old.objects:
 if o.type in ['LIGHT','CAMERA']:
  oo=o.copy()
  if o.type=='CAMERA':oo.data=o.data.copy()
  oo.name='Fitted studio '+o.name;fit.collection.objects.link(oo)
  if o.type=='CAMERA':fit.camera=oo
def neutral_eye_material():
 m=bpy.data.materials.new('Neutral anatomical pupil and iris (preview only)')
 m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.36;bs.inputs['Specular IOR Level'].default_value=.30
 tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0])
 def binary(op,a,b):
  q=n.new('ShaderNodeMath');q.operation=op
  for k,j in enumerate([a,b]):
   if isinstance(j,(int,float)):q.inputs[k].default_value=j
   else:l.new(j,q.inputs[k])
  return q.outputs[0]
 x=binary('SUBTRACT',sep.outputs['X'],.5);z=binary('SUBTRACT',sep.outputs['Z'],.5)
 r=binary('SQRT',binary('ADD',binary('MULTIPLY',x,x),binary('MULTIPLY',z,z)),0)
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]);e=ramp.color_ramp.elements[0];e.position=0;e.color=(.034,.030,.028,1)
 for p,col in [(.092,(.034,.030,.028,1)),(.107,(.25,.225,.20,1)),(.194,(.32,.29,.26,1)),(.228,(.13,.12,.11,1)),(.244,(.72,.68,.63,1))]:
  e=ramp.color_ramp.elements.new(p);e.color=col
 l.new(r,ramp.inputs['Fac'])
 mask=binary('LESS_THAN',sep.outputs['Y'],.28)
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=(.72,.68,.63,1)
 l.new(mask,mix.inputs[0]);l.new(ramp.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 return m
mat=neutral_eye_material()
for e in eye0:e.data.materials.clear();e.data.materials.append(mat)
copy=base.copy();copy.data=base.data.copy();copy.name='A01 fitted female head (source topology retained)';fit.collection.objects.link(copy)
a=np.load(D/'final-verts-private.npz');v=a['vertices'];source=a['source']
assert len(v)==len(copy.data.vertices)
assert np.max(np.abs(np.array([x.co[:]for x in base.data.vertices])-source))<1e-7
for q,xyz in zip(copy.data.vertices,v):q.co=xyz
copy.data.update()
shifts={o['name']:o['translation_m']for o in json.load(open(D/'eye-translations-private.json'))}
eyef=[]
for e in eye0:
 o=e.copy();o.data=e.data.copy();o.name=e.name.replace('A_female_base','A01 fitted');fit.collection.objects.link(o)
 o.location+=Vector(shifts[e.name]);eyef.append(o)
# Audits. Base and actual evaluated geometry are compared with the same topology.
def evaluated(s,h):
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=h.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles()
 pts=[v.co.copy()for v in m.vertices];tris=[tuple(t.vertices)for t in m.loop_triangles]
 e.to_mesh_clear();return pts,tris
def basegeom(h):
 h.data.calc_loop_triangles();return [v.co.copy()for v in h.data.vertices],[tuple(p.vertices)for p in h.data.loop_triangles]
def overlaps(geom):
 pts,tri=geom
 tree=BVHTree.FromPolygons(pts,tri,all_triangles=True,epsilon=0)
 # BVH primitive overlap, exclude identical/adjacent triangles.
 raw=tree.overlap(tree)
 unique={(i,j)for i,j in raw if i<j and not set(tri[i]).intersection(tri[j])}
 return unique,tree
bs,fs=basegeom(base),basegeom(copy)
bo,_=overlaps(bs);fo,_=overlaps(fs)
be,fe=evaluated(old,base),evaluated(fit,copy)
assert be[1]==fe[1] and bs[1]==fs[1]
print('starting actual subdiv overlap',len(be[0]),len(be[1]),flush=True)
eo,bt=overlaps(be);ef,ft=overlaps(fe)
print('overlap baseline/fit',len(eo),len(ef),'new',len(ef-eo),flush=True)
# Transfer each manually chosen source surface point through its actual nearest
# evaluated triangle's barycentric coordinates. Eye poles translate rigidly.
from mathutils.geometry import barycentric_transform
diag=json.load(open(D/'fit-private-diagnostics.json'))
source_lm=[]
for r in diag['landmarks']:
 p=Vector(np.array(r['source_mm'])/1000)
 iseye='pupil_center' in r['name']or r['name']=='eye_visible_center'
 if iseye:
  e=min(eye0,key=lambda o:abs(np.mean([v.co.x for v in o.data.vertices])-p.x));delta=Vector(shifts[e.name]);q=p+delta;dist=0.
 else:
  near,normal,i,dist=bt.find_nearest(p);ids=be[1][i]
  q=barycentric_transform(near,*[be[0][j]for j in ids],*[fe[0][j]for j in ids])
 source_lm.append({'name':r['name'],'view':r['view'],'source_mm':list(np.array(p)*1000),'fit_actual_mm':list(np.array(q)*1000),'source_surface_projection_mm':dist*1000})
json.dump(source_lm,open(D/'actual-landmarks-private.json','w'),indent=2)
# Exact mesh identity, no private image/project embeds.
uv0=np.array([u.uv[:]for u in base.data.uv_layers[0].data]);uv1=np.array([u.uv[:]for u in copy.data.uv_layers[0].data])
audit={'source_topology':{'vertices':len(bs[0]),'triangles':len(bs[1]),'quad_polygons':len(base.data.polygons),'evaluated_vertices':len(be[0]),'evaluated_triangles':len(be[1]),'unchanged_candidate_connectivity':bs[1]==fs[1] and be[1]==fe[1],'uv_loop_count':len(uv0),'uv_exact':bool(np.array_equal(uv0,uv1))},'self_overlap_bvh_nonadjacent_triangle_pairs':{'base_source':len(bo),'base_fit':len(fo),'base_new':len(fo-bo),'subdiv_source':len(eo),'subdiv_fit':len(ef),'subdiv_new':len(ef-eo),'subdiv_removed':len(eo-ef),'note':'BVH primitive overlaps excluding triangles sharing a vertex; diagnostic comparison, not a complete manifold/intersection certification'},'eyes_rigid_translation':all(np.array_equal(np.array([v.co[:]for v in e.data.vertices]),np.array([v.co[:]for v in f.data.vertices]))for e,f in zip(eye0,eyef)),'private_reference_images_embedded':False,'skinned_or_rigged':False,'old_face_used':False}
# Angle-specific camera framing, common between baseline and fit, include whole
# cranium. Preview deliberately crops the temporary ragged bottom neck seam.
views={'front':((0,-1.3,0),(0,0,-.010)),'three-quarter':((-.92,-.92,0),(0,.033,-.010)),'profile':((-1.3,0,0),(0,.040,-.010))}
for s,lab in [(old,'baseline'),(fit,'fitted')]:
 bpy.context.window.scene=s;c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=.277
 for name,(direction,target)in views.items():
  target=Vector(target);c.location=target+Vector(direction);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(D/f'{lab}-{name}.png');bpy.ops.render.render(write_still=True)
  print('RENDERED',lab,name,flush=True)
 # save an initial forward-facing scene
 target=Vector(views['front'][1]);c.location=target+Vector(views['front'][0]);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
bpy.context.window.scene=fit
# Remove unused objects/data, including detached B/C meshes and any hidden image.
for o in list(bpy.data.objects):
 if not o.users_scene:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
for i in list(bpy.data.images):
 if i.type!='RENDER_RESULT':bpy.data.images.remove(i,do_unlink=True)
for t in list(bpy.data.texts):bpy.data.texts.remove(t,do_unlink=True)
assert not list(bpy.data.libraries) and not list(bpy.data.texts) and not any(i.packed_file for i in bpy.data.images)
# Avoid exposing any private absolute paths as render output setting.
for s in bpy.data.scenes:s.render.filepath='//render/'
bpy.context.preferences.filepaths.save_version=0
out=D/'V277-new-head-multiview-fit.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
audit.update({'blend_bytes':out.stat().st_size,'blend_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scenes':[s.name for s in bpy.data.scenes],'image_datablocks':[i.name for i in bpy.data.images],'text_datablocks':[],'linked_libraries':[]})
json.dump(audit,open(D/'actual-geometry-audit.json','w'),indent=2);print(json.dumps(audit,indent=2),flush=True)
