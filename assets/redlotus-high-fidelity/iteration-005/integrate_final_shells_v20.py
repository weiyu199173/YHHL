import bpy,math,json,numpy as np,bmesh
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v19.blend'));s=bpy.context.scene
col=bpy.data.collections.new('V20 fitted independent angular shoulder and forearm overlays, continuous boots');s.collection.children.link(col)
def material(n,c,r=.35,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
silver=material('V20 brushed silver continuous boot toe cap',(.52,.58,.65),.28,.86);black=material('V20 boot dark seal edge',(.025,.030,.036),.43,.35)
def T(p,sc=(1,1,1),q=None):return Matrix.Translation(Vector(p))@(q.to_matrix().to_4x4() if q else Matrix.Identity(4))@Matrix.Diagonal((*sc,1))
def mount(file,name,matrix):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/file));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new(name);s.collection.children.link(cl);n=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=matrix@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  cl.objects.link(o);n+=1
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 return n
def tube(n,p,r,m,cyclic=False):
 if len(p)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(p)-1);sp.use_cyclic_u=cyclic
 for v,q in zip(sp.points,p):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
def patch_from_boot(ub,tag,dg):
 ev=ub.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.transform(bm,matrix=ev.matrix_world,verts=list(bm.verts));ev.to_mesh_clear()
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 # Transverse crop follows real boot geometry, not a guessed top patch that causes exposed triangles.
 geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
 bmesh.ops.bisect_plane(bm,geom=geom,dist=.000001,plane_co=(0,-.090,0),plane_no=(0,1,0),clear_outer=True,clear_inner=False)
 geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
 bmesh.ops.bisect_plane(bm,geom=geom,dist=.000001,plane_co=(0,0,-1.3998),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
 # Remove any remaining bottom-facing polygons; preserve rounded toe wall/upper faces.
 bad=[f for f in bm.faces if f.normal.z<-.60]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 bm.normal_update()
 # expand actual curved boot upper surface to a separate shell. Use robust normals and extra slight fore-aft clearance.
 for v in bm.verts:v.co+=v.normal*.0018
 bm.normal_update()
 boundary=[(e.verts[0].co.copy(),e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
 mesh=bpy.data.meshes.new(tag+' V20 trimmed continuous real toe shell');bm.to_mesh(mesh);n=len(bm.faces);bm.free();o=bpy.data.objects.new(mesh.name,mesh);col.objects.link(o);mesh.materials.append(silver)
 for p in mesh.polygons:p.use_smooth=True
 so=o.modifiers.new('Removable metal wall thickness','SOLIDIFY');so.thickness=.0015;so.offset=0
 be=o.modifiers.new('Toe fine edge fillet','BEVEL');be.width=.00065;be.segments=3
 # fine black seam only at intentional rear trim of silver shell, no floating points at toe front.
 seg=[a for a,b in boundary if abs(a.y+.09)<.004]+[b for a,b in boundary if abs(b.y+.09)<.004]
 if seg:
  unique={tuple(round(x,5) for x in p):p for p in seg};pts=sorted(unique.values(),key=lambda p:p.x)
  tube(tag+' toe shell actual rear black seam',pts,.0007,black)
 return n
dg=bpy.context.evaluated_depsgraph_get();counts=[]
for sign,tag in [(1,'R'),(-1,'L')]:
 # New shoulder plates, exact known body mount from corrected V14 dimensions.
 for o in list(s.objects):
  if o.name.startswith(tag+' shoulder pauldron | ') or o.name.startswith(tag+' silver shoulder rim upper geometry') or o.name.startswith(tag+' actual curved shoulder top silver applique'):
   o.hide_render=True;o.hide_viewport=True
 p=(sign*.150,.012,-.071);counts.append((tag+' Bob shoulder lamella',mount('shoulder-lamella-v22.glb',tag+' V20 detachable layered red shoulder',T(p,(sign*1.08,1.17,1.02)))))
 # Determine actual center endpoints on existing independent forearm core rather than old pre-proportion transforms.
 old=s.objects.get(tag+' forearm silver shell | inner_shell')
 if old:
  ev=old.evaluated_get(dg);me=ev.to_mesh();A=np.array([tuple(ev.matrix_world@v.co) for v in me.vertices]);ev.to_mesh_clear()
  low=np.mean(A[A[:,2]<=np.quantile(A[:,2],.07)],axis=0);high=np.mean(A[A[:,2]>=np.quantile(A[:,2],.93)],axis=0)
  u=Vector(high-low);direction=u.normalized();length=u.length/.86
  a=Vector(low)-direction*(length*.07)
  # overlay sits along actual parent tube axis; user hardware remains independent, old front silver shell hidden not deleted.
  S=T(a,(1.03,1.03,length/.167),Vector((0,0,1)).rotation_difference(direction))
  for o in list(s.objects):
   if o.name.startswith(tag+' forearm silver shell | ') and any(k in o.name for k in ['silver_face','left_edge','center_recess','center_relief','central_inset','front_socket']):
    o.hide_render=True;o.hide_viewport=True
  counts.append((tag+' Bob fitted actual forearm inlay',mount('forearm-inset-v21.glb',tag+' V20 separately mounted precision forearm overlay',S)))
 # V15 adaptive toe patch preserved but hidden. New continuous trimmed shell based on real actual warped boot mesh.
 for o in list(s.objects):
  if o.name.startswith(tag+' V15 adaptive genuine wide boot silver toe shell') or o.name.startswith(tag+' V15 actual boot silver shell edge') or (o.name.startswith(tag+' boot | ') and 'silver_toe' in o.name):
   o.hide_render=True;o.hide_viewport=True
 ub=s.objects.get(tag+' boot | upper')
 if ub:
  dg=bpy.context.evaluated_depsgraph_get();counts.append((tag+' exact continuous toe patch faces',patch_from_boot(ub,tag,dg)))
 # Remove stray tiny decorative upper arm square plates that became loose after proportions changed; true source shell retains inset.
 for o in list(s.objects):
  if o.name.startswith(tag+' silver elbow cuff outer rim'):
   o.hide_render=True;o.hide_viewport=True
# Reduce visible empty flat lower abdominal center. Reference source has red spiral and layered dark central case already modeled.
# Keep visual appearance and source names stable for next multi-step proof.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=56;s.render.resolution_x=1100;s.render.resolution_y=1600;s.render.filepath='//v20-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v20.blend'),compress=True)
(R/'shells-study-v20.json').write_text(json.dumps({'mounted_independent_bob_parts_and_actual_foot_faces':counts,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=48
  for o in s.objects:
   if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.87;o.location.x-=.33
   if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.72
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v20-'+name+'.png'));bpy.ops.render.render(write_still=True)
