import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v60.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def ctr(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def shade(o,name,c,r,metal):
 m=o.data.materials[0].copy();m.name=name;o.data.materials[0]=m;b=m.node_tree.nodes.get('Principled BSDF')
 if not b.inputs['Base Color'].is_linked:b.inputs['Base Color'].default_value=(*c,1)
 b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=.12
 return m
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 plate=s.objects[tag+' knee guard | face_plate'];rim=s.objects[tag+' knee guard | face_rim'];slot=s.objects[tag+' knee guard | status_slot'];line=s.objects[tag+' knee guard | status_line']
 # Source's large knee cap reads graphite steel, not polished silver-white. Maintain independent modeled recess, rim, spot.
 shade(plate,tag+' V61 brushed graphite knee face',(.070,.086,.101),.42,.70)
 shade(rim,tag+' V61 narrow subdued gray rim',(.23,.275,.31),.36,.83)
 tr=tree(plate);C=ctr(plate);z=C.z-.026
 p,n,k,d=tr.ray_cast(Vector((C.x,-1,z)),Vector((0,1,0)))
 assert p is not None
 # Reposition both existing native slot and red inlay onto the visible face, maintaining matched relative assembly.
 before=[list(ctr(slot)),list(ctr(line))]
 slotdelta=(p+Vector((0,-.0018,0)))-ctr(slot)
 m=slot.matrix_world.copy();m.translation+=slotdelta;slot.matrix_world=m
 linedelta=(p+Vector((0,-.0040,0)))-ctr(line)
 m=line.matrix_world.copy();m.translation+=linedelta;line.matrix_world=m
 # Preserve actual red accent but provide enough contrast against graphite.
 lm=line.data.materials[0].copy();lm.name=tag+' V61 subtle red face accent';line.data.materials[0]=lm;b=lm.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Strength'].default_value=1.5
 stats[tag]={'face_material':'dark satin graphite','source_surface_hit':list(p),'prior_slot_line_centers':before,'slot_translation_mm':slotdelta.length*1000,'red_line_translation_mm':linedelta.length*1000}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v61-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v61.blend'),compress=True)
(R/'knee-finish-study-v61.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V61 actual knee close inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.30,-1.25,-.87);cam.rotation_euler=(Vector((0,-.03,-.97))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.62;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=36;s.render.filepath=str(R/'v61-knees.png');bpy.ops.render.render(write_still=True)
