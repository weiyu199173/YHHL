"""Replace only lower alpha-card contribution with individually swept, tapered native fibers.
The original four card meshes, UVs and 21 morphs remain intact; disabling one modifier
(and hiding the two new curve objects) restores previous cards."""
import bpy,numpy as np,json,hashlib,os,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();variant=os.getenv('RL_VARIANT','A');bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v274.blend'))
char=bpy.data.collections['RED LOTUS • editable character'];body=bpy.data.objects['Continuous organic body and flexible suit'];old=bpy.data.objects['Independent lashes'];m=old.data
def arr(d,attr,w,dtype=np.float32):
 a=np.empty((len(d),w),dtype=dtype);d.foreach_get(attr,a.ravel());return a
def sha(d):return hashlib.sha256(d.tobytes()).hexdigest()
raw={'verts':sha(arr(m.vertices,'co',3)),'edges':sha(arr(m.edges,'vertices',2,np.int32)),'loops':sha(arr(m.loops,'vertex_index',1,np.int32)),'uvs':{x.name:sha(arr(x.data,'uv',2))for x in m.uv_layers},'keys':{k.name:[sha(arr(k.data,'co',3)),k.value,k.relative_key.name]for k in m.shape_keys.key_blocks},'mat_names':[ma.name for ma in m.materials]}
j=json.load(open(R/'lash-card-inventory-v274.json'));comps=j['connected_components'];lower=[c for c in comps if c['faces']==44]
assert len(lower)==2 and len(m.vertices)==250 and len(m.polygons)==184 and len(m.shape_keys.key_blocks)==22
ids=sorted(i for c in lower for i in c['face_ids']);assert len(ids)==88
a=m.attributes.new('V275 suppress only original lower eyelash cards','BOOLEAN','FACE');flags=np.zeros(len(m.polygons),bool);flags[ids]=True
a.data.foreach_set('value',flags)
ng=bpy.data.node_groups.new('V275 reversible evaluated lower-card suppression','GeometryNodeTree')
ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
ni=ng.nodes.new('NodeGroupInput');ni.location=(-400,120)
na=ng.nodes.new('GeometryNodeInputNamedAttribute');na.data_type='BOOLEAN';na.inputs['Name'].default_value=a.name;na.location=(-400,-60)
nd=ng.nodes.new('GeometryNodeDeleteGeometry');nd.domain='FACE';nd.mode='ALL';nd.location=(-60,120)
no=ng.nodes.new('NodeGroupOutput');no.location=(200,120)
ng.links.new(ni.outputs['Geometry'],nd.inputs['Geometry']);ng.links.new(na.outputs['Attribute'],nd.inputs['Selection']);ng.links.new(nd.outputs['Geometry'],no.inputs['Geometry'])
mod=old.modifiers.new('V275 reversible hide lower cards ONLY','NODES');mod.node_group=ng
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ee=old.evaluated_get(dg);em=ee.to_mesh();evaluated=[len(em.vertices),len(em.polygons)];ee.to_mesh_clear();assert evaluated==[130,96],evaluated
mod.show_viewport=False;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ee=old.evaluated_get(dg);em=ee.to_mesh();disabled=[len(em.vertices),len(em.polygons)];ee.to_mesh_clear();assert disabled==[250,184]
mod.show_viewport=True;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
assert raw=={'verts':sha(arr(m.vertices,'co',3)),'edges':sha(arr(m.edges,'vertices',2,np.int32)),'loops':sha(arr(m.loops,'vertex_index',1,np.int32)),'uvs':{x.name:sha(arr(x.data,'uv',2))for x in m.uv_layers},'keys':{k.name:[sha(arr(k.data,'co',3)),k.value,k.relative_key.name]for k in m.shape_keys.key_blocks},'mat_names':[ma.name for ma in m.materials]}
def bvh(o):
 ev=o.evaluated_get(dg);me=ev.to_mesh();points=[o.matrix_world@v.co for v in me.vertices];polys=[tuple(p.vertices)for p in me.polygons];b=BVHTree.FromPolygons(points,polys);ev.to_mesh_clear();return b
bs=bvh(body)
def sd(tree,p):
 q,n,_,d=tree.find_nearest(p)
 return float((p-q).dot(n)),float(d),n
def curve_mat(name,c,rough):
 ma=bpy.data.materials.new(name);ma.use_nodes=True;p=ma.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.35
 return ma
palette=[curve_mat(f'V275 fine natural lower lash tone {i}',c,.65)for i,c in enumerate([(.055,.027,.020),(.072,.035,.026),(.040,.019,.016)])]
C={'A':{'count':25,'len_scale':1.0,'radii':(.75,1.0)},'B':{'count':35,'len_scale':.80,'radii':(.83,1.15)},'C':{'count':33,'len_scale':1.0,'radii':(.84,1.12)}}[variant]
rng=np.random.default_rng(2751);proof={'variant':variant,'baseline':'V274','native_card_mesh':raw,'masked_lower_face_ids':ids,'bool_face_mask_sha256':sha(flags),'native_card_vertices_faces':[250,184],'evaluated_enabled_vertices_faces':evaluated,'evaluated_disabled_vertices_faces':disabled,'no_native_card_loss':True,'curve_groups':[]}
for side in ('L','R'):
 rim=bpy.data.objects[f'V249 {side} actual lower mucosal edge'];sp=rim.data.splines[0];P=np.array([rim.matrix_world@Vector(p.co[:3])for p in sp.points]);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];length=arc[-1]
 # Ensure ordered inner->outer.
 if abs(P[0,0])>abs(P[-1,0]):P=P[::-1].copy();arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];length=arc[-1]
 eye=bvh(bpy.data.objects[f'V244 native isolated {side} outer cornea']);globe=bvh(bpy.data.objects[f'V244 native isolated {side} inner globe'])
 cc=bpy.data.curves.new(f'V275 {side} actual aperture-rooted lower fibers','CURVE');cc.dimensions='3D';cc.resolution_u=3;cc.bevel_depth={'A':.000017,'B':.000028,'C':.000045}[variant];cc.bevel_resolution=2;cc.use_fill_caps=True
 for mat in palette:cc.materials.append(mat)
 ob=bpy.data.objects.new(cc.name,cc);rim.users_collection[0].objects.link(ob)
 # Candidate roots: arc spacing with deterministic jitter, leave inner/outer endpoints alone.
 n=C['count'];ts=np.clip(np.linspace(.085,.955,n)+rng.uniform(-.010,.010,n),.05,.975);ts.sort()
 records=[];skips=[]
 sign=-1 if side=='L' else 1
 for ii,t in enumerate(ts):
  p=Vector([np.interp(t*length,arc,P[:,k])for k in range(3)])
  # Use actual native body/cornea nearest normals. The tiny extra forward offset
  # is physical lift, not a screen-space displacement. Find a valid root near skin.
  bd,_,bn=sd(bs,p);_,_,en=sd(eye,p);_,_,gn=sd(globe,p)
  root=None
  for fy in ((.00006,.00010,.00003,.00014,0,.00018) if variant=='C' else (0,.00003,.00006,.00010,.00014,.00018)):
   for down in (0,.00003,.00007,.00012):
    q=p+Vector((0,-fy,-down))
    b0,dist,_=sd(bs,q);e0=sd(eye,q)[0];g0=sd(globe,q)[0]
    if -.000018<=b0<=.00018 and dist<=.00019 and min(e0,g0)>=.000012:
     root=q;break
   if root is not None:break
  if root is None:skips.append({'index':ii,'arc_fraction':float(t),'reason':'near lid/cornea no safe skin root'});continue
  # Lower lash length and tilt: short medial, longer mid/outer, natural stochastic variation.
  ll=C['len_scale']*(.00052+.00154*math.sin(math.pi*(.18+.65*t)))*rng.uniform(.68,1.18)
  rad=float(rng.uniform(*C['radii']));sidelean=sign*(.08+.28*t+rng.uniform(-.06,.06))
  # Roots emerge anteriorly, shafts bend downward and slightly towards the outer canthus.
  radii=np.array([1.,.94,.85,.73,.60,.44,.29,.15,.045])*rad
  path=None;best=None
  for fwd in ((.68,.84,1.04,1.26) if variant=='A' else ((.95,1.15,1.35,1.55) if variant=='B' else (.74,.95,1.15,1.35,1.55))):
   pts=[]
   for u in np.linspace(0,1,9):
    pts.append(root+Vector((sidelean*ll*u**1.30,-ll*(fwd*u+.12*u*u),-ll*((.29*u+.83*u*u) if variant=='C' else (.19*u+.71*u*u)))))
   db=[sd(bs,x)[0]for x in pts];de=[sd(eye,x)[0]for x in pts];dglo=[sd(globe,x)[0]for x in pts]
   # Root can seat very slightly inside skin; centerline beyond root and shaft envelope clear.
   envelope=np.asarray(radii)*cc.bevel_depth
   if min(np.array(db[1:])-envelope[1:])>=.000003 and min(np.array(de)-envelope)>=-.000006 and min(np.array(dglo)-envelope)>=-.000006:
    path=pts;best=(db,de,dglo);break
  if path is None:skips.append({'index':ii,'arc_fraction':float(t),'reason':'no collision-free shaft candidate'});continue
  s=cc.splines.new('POLY');s.points.add(len(path)-1)
  for u,pt,r in zip(s.points,path,radii):u.co=(*pt,1.);u.radius=float(r)
  s.material_index=int(rng.choice(3,p=[.60,.28,.12]))
  ar=np.asarray(path);records.append({'root_world_mm':list(1000*root),'root_offset_mm':float((root-p).length*1000),'root_body_signed_mm':float(best[0][0]*1000),'actual_length_mm':float(np.linalg.norm(np.diff(ar,axis=0),axis=1).sum()*1000),'point_count':len(path),'root_radius_um':float(radii[0]*cc.bevel_depth*1e6),'tip_radius_um':float(radii[-1]*cc.bevel_depth*1e6),'min_nonroot_body_envelope_mm':float(min(np.asarray(best[0][1:])-envelope[1:])*1000),'min_cornea_envelope_mm':float(min(np.asarray(best[1])-envelope)*1000),'min_globe_envelope_mm':float(min(np.asarray(best[2])-envelope)*1000)})
 assert len(records)>=16,(side,records,skips)
 proof['curve_groups'].append({'object':ob.name,'root_line':rim.name,'actual_root_line_length_mm':float(length*1000),'actual_fibers':len(records),'skipped':skips,'control_points':sum(x['point_count']for x in records),'records':records,'native_curves_independently_editable':True})
(R/'lower-lash-build-v275.json').write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items()if k not in ('native_card_mesh','masked_lower_face_ids','curve_groups')});print([(g['object'],g['actual_fibers'],len(g['skipped']))for g in proof['curve_groups']])
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v275.blend'),compress=True)
