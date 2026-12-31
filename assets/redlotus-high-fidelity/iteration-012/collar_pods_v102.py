import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v101.blend'));s=bpy.context.scene;neck=bpy.data.collections['04 Neck collar and circular ornaments'];body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V102 rounded collar pod sculpted warm satin alloy',(.49,.53,.57),.31,.79)
dark=mat('V102 collar pod decorative black perimeter',(.022,.027,.033),.42,.45)
stats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 group=[o for o in s.objects if not o.hide_render and o.type=='MESH' and o.name.startswith(tag+' V15 rounded layered ornamental collar pod | ')]
 assert len(group)==14
 case=next(o for o in group if o.name.endswith(' | case'));ring=next(o for o in group if o.name.endswith(' | outer_bezel'))
 C=center(case);a=(center(ring)-C).normalized()
 # Source's oval-looking face is still circular in 3D: angle both real existing pods farther outward.
 target=Vector((sg*.72,-.69,.09)).normalized()
 T=Matrix.Translation(C)@a.rotation_difference(target).to_matrix().to_4x4()@Matrix.Translation(-C)
 for o in group:o.matrix_world=T@o.matrix_world
 # Actual depth/rounded shell remains true native Bob geometry; switch its visual side alloy to source warm silver.
 case.data.materials.clear();case.data.materials.append(silver)
 # Source dark round face has simpler red rings; reduce conspicuous tiny center red pin to darker red rather than deleting.
 pin=next(o for o in group if o.name.endswith(' | core_red_pin'));m=pin.data.materials[0].copy();m.name=tag+' V102 understated red center';m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.13,.006,.012,1);pin.data.materials[0]=m
 stats[tag]={'actual_separately_editable_pod_parts':len(group),'old_axis':list(a),'new_axis':list(target),'axis_angle_change_degrees':math.degrees(a.angle(target)),'silver_outer_case_actual_mesh_vertices':len(case.data.vertices)}
# Black bib is much broader than source. Recolor actual garment across upper shoulders under the existing independently fitted collar.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
colors={}
for o in (body,gar):
 a=o.data.color_attributes.get('CostumeColor');n=0
 for v in o.data.vertices:
  x,y,z=v.co;X=abs(x)
  if not .052<X<.173 or not -.092<z<.012 or y>.045:continue
  w=smooth((X-.052)/.026)*smooth((.173-X)/.02)*smooth((.012-z)/.028)*smooth((z+.092)/.029)*smooth((.045-y)/.05)
  if w<.045:continue
  c=Vector(a.data[v.index].color[:3]);q=Vector((.27,.01,.021));a.data[v.index].color=(*(c.lerp(q,w*.94)),1);n+=1
 colors[o.name]=n
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v102-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v102.blend'),compress=True)
(R/'collar-pod-study-v102.json').write_text(json.dumps({'pod_stats':stats,'local_upper_garment_color_points':colors,'native_round_geometry_preserved':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V102 real collar inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.15,-.80,.06);cam.rotation_euler=(Vector((0,-.01,-.025))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.37;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=900;s.cycles.samples=30;s.render.filepath=str(R/'v102-collar.png');bpy.ops.render.render(write_still=True)
