"""Private actual assembly preview: reuse historical costume/rigid ornaments,
remove the old face from an independent render copy, mount new B head and
independent eye meshes. Do not overwrite either source or claim final rig."""
import bpy,numpy as np,bmesh,json,hashlib,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
R=Path.cwd();D=R/'fit-006';source=D/'body-restore/private-render-copy-v276.blend';headfile=D/'V281-independent-BC-fit-editable.blend'
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
oldbody=bpy.data.objects['Continuous organic body and flexible suit'];bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();old_eval=oldbody.evaluated_get(dg)
me=bpy.data.meshes.new_from_object(old_eval,preserve_all_data_layers=True,depsgraph=dg);me.transform(oldbody.matrix_world)
old_after=bpy.data.objects.new('V281 preview | preserved body below detachable head',me);oldbody.users_collection[0].objects.link(old_after)
oldbody.hide_render=True;oldbody.hide_viewport=True
# In the independent preview copy remove the old complete face and retain the
# original historical body and rigid accessories outside the cut.
def cut(mesh,above,z):
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=above,clear_outer=not above)
 bm.verts.index_update();bm.edges.index_update();ring={v for e in bm.edges if len(e.link_faces)==1 for v in e.verts if abs(v.co.z-z)<1e-5}
 for v in ring:v.co.z=z
 ids=sorted(v.index for v in ring);coords=np.array([bm.verts[i].co[:] for i in ids]) if False else None
 bm.verts.ensure_lookup_table();coords=np.array([bm.verts[i].co[:]for i in ids])
 deg=Counter(v.index for e in bm.edges if len(e.link_faces)==1 and all(q in ring for q in e.verts)for v in e.verts)
 assert len(ids)>10 and len(deg)==len(ids) and set(deg.values())=={2}
 bm.to_mesh(mesh);bm.free();mesh.update();return np.array(ids),coords
zcut=.035
bodyids,bodyring=cut(me,False,zcut)
for o in list(s.objects):
 if any(c.name.startswith('01 Face')for c in o.users_collection) and not any(x in o.name for x in ['forehead medallion','cheek inlay']):
  o.hide_render=True;o.hide_viewport=True
# Append independent B source fitter only. No older head geometry used.
with bpy.data.libraries.load(str(headfile),link=False) as (a,b):
 b.objects=[n for n in a.objects if n.startswith('B_animation_head ') and ('neutral head subset'in n or '.sclera.'in n or '.iris.'in n)]
col=bpy.data.collections.new('V281 independent new head assembly preview');s.collection.children.link(col)
for o in b.objects:col.objects.link(o)
h=next(o for o in b.objects if 'neutral head subset'in o.name)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();eh=h.evaluated_get(dg)
hm=bpy.data.meshes.new_from_object(eh,preserve_all_data_layers=True,depsgraph=dg);hm.transform(h.matrix_world)
shift=np.array([0.,-.0896,.1661]);hm.transform(Matrix.Translation(Vector(shift)))
head=bpy.data.objects.new('V281 B | independent evaluated head, separate detachable neck',hm);col.objects.link(head);h.hide_render=True;h.hide_viewport=True
for o in b.objects:
 if o!=h:o.location+=Vector(shift)
# Match the two actual independent neck rings by exact angular interpolation.
hid,hring=cut(hm,True,zcut)
center=(bodyring[:,:2].min(0)+bodyring[:,:2].max(0))/2
def polar(r,c):
 xy=r[:,:2]-c;ang=np.arctan2(xy[:,1],xy[:,0]);idx=np.argsort(ang);return ang[idx],xy[idx]
ba,bxy=polar(bodyring,center);ha,hxy=polar(hring,center)
def periodic(ang,val,q):
 a=np.r_[ang[-1]-2*np.pi,ang,ang[0]+2*np.pi];v=np.vstack([val[-1],val,val[0]])
 return np.column_stack([np.interp(q,a,v[:,j])for j in [0,1]])
P=np.array([v.co[:]for v in hm.vertices]);angles=np.arctan2(P[:,1]-center[1],P[:,0]-center[0]);off=periodic(ba,bxy,angles)-periodic(ha,hxy,angles)
u=np.clip((.052-P[:,2])/(.052-zcut),0,1);gate=u*u*(3-2*u);Q=P.copy();Q[:,:2]+=off*gate[:,None]
hm.vertices.foreach_set('co',Q.astype(np.float32).ravel());hm.update()
ring=Q[hid];angs=np.arctan2(ring[:,1]-center[1],ring[:,0]-center[0]);err=np.linalg.norm(ring[:,:2]-(center+periodic(ba,bxy,angs)),axis=1)
assert err.max()<.0005
# The head mount uses the newly fitted outer geometry. Real brow fibers and
# a restrained local lip color attribute make the preview readable; no
# texture from the private design is projected.
hm.calc_loop_triangles();p=np.array([v.co[:]for v in hm.vertices]);tri=[tuple(t.vertices)for t in hm.loop_triangles];tree=BVHTree.FromPolygons([Vector(v)for v in p],tri,all_triangles=True)
def surface(x,z):
 hit,n,i,dist=tree.ray_cast(Vector((x,-.5,z)),Vector((0,1,0)),.8)
 return hit,n
lm=np.load(D/'V281-B-fitted-front-landmarks-private.npz');xy=lm['points'][:,:2];W,H=lm['size'];xx=(xy[:,0]-W/2)*.25/H+shift[0];zz=-(xy[:,1]-H/2)*.25/H-.017+shift[2]
# Lip tint derived from the newly rendered model's outer lip contour; no
# external or private image pixels, and vertex geometry unchanged.
outer=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
poly=np.c_[xx[outer],zz[outer]];cent=poly.mean(0);dx=(p[:,0]-cent[0])/max((poly[:,0].max()-poly[:,0].min())/2,1e-5);dz=(p[:,2]-cent[1])/max((poly[:,1].max()-poly[:,1].min())/2,1e-5)
# Exact 2D polygon winding + segment distance as a soft cosmetic mask.
q=p[:,[0,2]];inside=np.zeros(len(q),bool);dist=np.full(len(q),99.)
for a,c in zip(poly,np.roll(poly,-1,axis=0)):
 inside^=((a[1]>q[:,1])!=(c[1]>q[:,1]))&(q[:,0]<(c[0]-a[0])*(q[:,1]-a[1])/(c[1]-a[1]+1e-15)+a[0])
 d=c-a;u=np.clip(((q-a)@d)/max(d@d,1e-15),0,1);dist=np.minimum(dist,np.linalg.norm(q-a-u[:,None]*d,axis=1))
lip=np.where(inside,1.,np.exp(-.5*(dist/.0007)**2))*np.clip((-.100-p[:,1])/.008,0,1)
attrib=hm.color_attributes.new(name='V281 procedural skin and lip preview',type='FLOAT_COLOR',domain='POINT')
base=np.array([.57,.35,.25]);red=np.array([.35,.095,.085]);colors=np.c_[base+lip[:,None]*(red-base)*.75,np.ones(len(p))].astype(np.float32);attrib.data.foreach_set('color',colors.ravel())
skin=bpy.data.materials.new('V281 preview skin - independent native vertex color');skin.use_nodes=True;n=skin.node_tree.nodes['Principled BSDF'];n.inputs['Roughness'].default_value=.48;n.inputs['Subsurface Weight'].default_value=.06;n.inputs['Subsurface Radius'].default_value=(1,.45,.24);n.inputs['Subsurface Scale'].default_value=.006
at=skin.node_tree.nodes.new('ShaderNodeVertexColor');at.layer_name=attrib.name;skin.node_tree.links.new(at.outputs['Color'],n.inputs['Base Color']);hm.materials.clear();hm.materials.append(skin)
for f in hm.polygons:f.material_index=0;f.use_smooth=True
# Actual brow strands anchored on new geometry, separate curves. Model's
# detected brow arrays are used only to place new groom, not copy old hair.
browmat=bpy.data.materials.new('V281 preview dark reddish brown brow hair');browmat.diffuse_color=(.043,.018,.014,1);browmat.use_nodes=True;browmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.043,.018,.014,1)
rng=np.random.default_rng(281);brow_count=0
for side,inds in [('L',[70,63,105,66,107]),('R',[336,296,334,293,300])]:
 pts=np.c_[xx[inds],zz[inds]];pts=pts[np.argsort(pts[:,0])]
 cu=bpy.data.curves.new('V281 new fitted brow '+side,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=.000073;cu.bevel_resolution=1;cu.materials.append(browmat)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob)
 for i in range(270):
  u=(i+rng.random())/270;x=np.interp(u,np.linspace(0,1,len(pts)),pts[:,0]);z=np.interp(u,np.linspace(0,1,len(pts)),pts[:,1])+rng.normal(0,.00065)+.0014
  # tapered hair direction follows outward direction of each brow.
  sign=-1 if x<0 else 1;length=rng.uniform(.0021,.0036);coords=[]
  for kf in np.linspace(0,1,4):
   x1=x+sign*length*kf*.65;z1=z+length*(kf*.7-.25*kf*kf);hit,n=surface(x1,z1)
   if hit is None:break
   coords.append(hit+n*(.00018+.0002*math.sin(math.pi*kf)))
  if len(coords)==4:
   sp=cu.splines.new('POLY');sp.points.add(3)
   for j,v in enumerate(coords):sp.points[j].co=(*v,1);sp.points[j].radius=1-.8*j/3
   brow_count+=1
# Rigid reposition face ornaments as preview only; do not change source geometry.
for token in ['forehead medallion','cheek inlay']:
 obs=[o for o in s.objects if token in o.name and not o.hide_render]
 if not obs:continue
 bounds=np.array([(o.matrix_world@Vector(v))[:]for o in obs for v in o.bound_box]);anchor=(bounds.min(0)+bounds.max(0))/2;hit,n=surface(anchor[0],anchor[2])
 if hit is None:
  for o in obs:o.hide_render=True
  continue
 delta=hit.y-bounds[:,1].max()-.0008
 for o in obs:o.location.y+=delta
# Make old complete source body not part of visible output; source file
# untouched and independent editable source B/C available separately.
# Keep the old hidden body and head copies in the private preview file for undo.
# Camera: actual full-body front, 3/4 and upper-body portrait, no image composite.
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.seed=281;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
c=bpy.data.objects.new('V281 actual assembly camera',bpy.data.cameras.new('V281 assembly camera'));s.collection.objects.link(c);s.camera=c
for view,dr,targ,scale,res in [
 ('full-front',(0,-3.7,0),(0,0,-.54),1.79,(800,1160)),
 ('full-three-quarter',(-2.62,-2.62,0),(0,0,-.54),1.79,(800,1160)),
 ('upper-portrait',(-.52,-1.45,.04),(0,-.025,-.09),.83,(840,1000)),
 ('head-near',(-.30,-.95,.015),(0,-.018,.157),.39,(820,940))]:
  t=Vector(targ);c.data.type='ORTHO';c.data.ortho_scale=scale;c.location=t+Vector(dr);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(D/f'V281-assembled-{view}.png');bpy.ops.render.render(write_still=True)
s.render.filepath='//render/';bpy.context.preferences.filepaths.save_version=0
f=D/'V281-private-assembled-preview.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
report={'preview_only':True,'body_source_sha':hashlib.sha256(source.read_bytes()).hexdigest(),'head_source_sha':hashlib.sha256(headfile.read_bytes()).hexdigest(),'preview_file':f.name,'preview_bytes':f.stat().st_size,'preview_sha':hashlib.sha256(f.read_bytes()).hexdigest(),'body_ring_vertices':len(bodyring),'head_ring_vertices':len(hring),'neck_angular_mapping_max_mm':float(err.max()*1000),'neck_morph_limited_below_z_mm':52,'brow_strands':brow_count,'independent_head_actual_vertices':len(hm.vertices),'separate_head_and_body_not_welded':True,'old_face_hidden_and_old_body_above_cut_removed_from_visible_copy':True,'no_original_reference_projected':True,'rigged':False,'fit_of_hair_headset_not_certified':True}
json.dump(report,open(D/'V281-assembly-private-proof.json','w'),indent=2)
print(report,flush=True)
