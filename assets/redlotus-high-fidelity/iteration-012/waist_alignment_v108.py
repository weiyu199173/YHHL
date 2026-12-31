import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v107.blend'));s=bpy.context.scene;archive=bpy.data.collections['Previous studies • omitted from render (recoverable)'];col=bpy.data.collections['06 Waist & pelvis accessories']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
# Actual render V107 exposed a missed independent red spiral and old bright center buckle.
spiral=s.objects['Lower belt embossed spiral'];bezel=s.objects['Lower spiral bezel'];C=center(spiral);B=center(bezel);D=Vector((B.x-C.x,B.y-.0058-C.y,B.z-C.z))
M=spiral.matrix_world.copy();M.translation+=D;spiral.matrix_world=M
old=s.objects['Central belt steel clasp'];hide(old)
# Source left front belt carries a restrained silver-edged short decoration, not a white rectangular central plate.
bt=tree(s.objects['Complete fitted waist belt']);steel=mat('V108 narrow warm brushed waist edge',(.40,.46,.49),.36,.76);P=[];z=-.439
for i in range(45):
 x=-.063+(.046)*i/44;p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 if p is not None:P.append(p+Vector((0,-.0030,0)))
assert len(P)>32
cu=bpy.data.curves.new('V108 left belt fine actual silver decorative bead','CURVE');cu.dimensions='3D';cu.bevel_depth=.00155;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
for v,p in zip(sp.points,P):v.co=(*p,1)
ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);cu.materials.append(steel)
# Current bright repeated strap squares distract from the original darker garment relief; darken only confirmed silver fittings.
trim=[]
for o in s.objects:
 if o.hide_render or o.type!='MESH' or center(o).z>-.16:continue
 name=o.name.lower()
 if not ('silver chest clasp' in name or 'bright coupler clasp' in name):continue
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  b=m.node_tree.nodes.get('Principled BSDF')
  if not b or b.inputs['Base Color'].is_linked:continue
  c=b.inputs['Base Color'].default_value
  if max(c[:3])<.06:continue
  m=m.copy();m.name='V108 lower visual subdued '+m.name;o.data.materials[i]=m;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*(c[j]*.63 for j in range(3)),1);b.inputs['Roughness'].default_value=max(.37,b.inputs['Roughness'].default_value)
 trim.append(o.name)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v108-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v108.blend'),compress=True)
(R/'waist-alignment-study-v108.json').write_text(json.dumps({'actual_spiral_movement_mm':[x*1000 for x in D],'actual_red_curve_center_after':list(center(spiral)),'actual_dark_bezel_center':list(B),'obsolete_center_buckle_archived':old.name,'surface_fitted_short_belt_edge_points':len(P),'selective_original_trim_objects_recolored':trim,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V108 actual waist inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.14,-.90,-.37);cam.rotation_euler=(Vector((0,-.014,-.41))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.45;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=900;s.cycles.samples=30;s.render.filepath=str(R/'v108-waist.png');bpy.ops.render.render(write_still=True)
