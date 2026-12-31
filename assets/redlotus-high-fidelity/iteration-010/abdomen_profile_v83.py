import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v82.blend'));s=bpy.context.scene;shell=s.objects['V38 dense anatomical sculpted flexible suit shell'];body=s.objects['Continuous organic body and flexible suit'];col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def ctr(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
group=[o for o in s.objects if not o.hide_render and o.type=='MESH' and o.name.startswith('V21 abdomen | ')]
assert len(group)>=10
P=[o.matrix_world@Vector(v) for o in group for v in o.bound_box];bounds1=[[min(q[i] for q in P),max(q[i] for q in P)] for i in range(3)]
# Preserve independent geometric spiral and decorative face; adjust only longitudinal depth (Y) and uniform front plane scale.
C=Vector((0,bounds1[1][1],sum(bounds1[2])/2));T=Matrix.Translation(C)@Matrix.Diagonal((.96,.78,.96,1))@Matrix.Translation(-C)
for o in group:o.matrix_world=T@o.matrix_world
tr=tree(shell);mount=s.objects.get('Wider fitted black central belly mount');cnt=0
if mount and not mount.hide_render:
 inv=mount.matrix_world.inverted()
 for v in mount.data.vertices:
  p=mount.matrix_world@v.co;x=p.x*.91;q,n,k,d=tr.ray_cast(Vector((x,-1,p.z)),Vector((0,1,0)))
  if q is not None:v.co=inv@(q+Vector((0,-.006,0)));cnt+=1
 mount.data.update()
# Subdue duplicate peripheral trim; maintain existing front decorations and distinct visible casing attachment.
trim=0
for o in col.objects:
 if o.hide_render or o.type!='MESH':continue
 if any(k in o.name.lower() for k in ('belly case narrow black side relief','tiny silver abdominal insert','small abdominal red pin')):
  q=ctr(o);d=Vector((-q.x*.07,.0019,0));M=o.matrix_world.copy();M.translation+=d;o.matrix_world=M;trim+=1
# Refit the long angled ornament above the case to maintain visual proximity to new shallower surface.
lead=s.objects.get('Asymmetric silver oblique decorative torso lead');lines=0
if lead and not lead.hide_render:
 inv=lead.matrix_world.inverted()
 for sp in lead.data.splines:
  if sp.type!='POLY':continue
  for v in sp.points:
   p=lead.matrix_world@Vector(v.co[:3]);w=max(0,1-abs(p.x)/.095);p.y+=.003*w;v.co=(*(inv@p),1);lines+=1
P=[o.matrix_world@Vector(v) for o in group for v in o.bound_box];bounds2=[[min(q[i] for q in P),max(q[i] for q in P)] for i in range(3)]
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v83-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v83.blend'),compress=True)
(R/'abdomen-profile-study-v83.json').write_text(json.dumps({'independent_bob_case_meshes':len(group),'old_world_bounds':bounds1,'new_world_bounds':bounds2,'actual_support_panel_points_refit':cnt,'side_trim_moved':trim,'angled_lead_points_refit':lines,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V83 real central decorative panel comparison');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.65,-.90,-.25);cam.rotation_euler=(Vector((0,-.04,-.34))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.47;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v83-abdomen.png');bpy.ops.render.render(write_still=True)
