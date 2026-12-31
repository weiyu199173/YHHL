import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v105.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];gar=s.objects['V38 dense anatomical sculpted flexible suit shell'];belt=s.objects['Complete fitted waist belt'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)'];col=bpy.data.collections['V51 sculpted asymmetric waist decorative assembly']
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def hit(trees,x,z):
 P=[]
 for tr in trees:
  p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:P.append(p)
 return min(P,key=lambda p:p.y) if P else None
old=[o for o in col.objects if not o.hide_render and o.name.startswith('V51 diagonal decorative waist fixture | ')];assert len(old)==8
C=sum((center(o) for o in old),Vector())/len(old)
for o in old:hide(o)
bt=tree(belt);gt=tree(gar);st=tree(body)
# Reference offset silver piece is on viewer right and slanted upward towards its outer end.
p=hit([bt,gt,st],.037,C.z+.003);assert p is not None
axis=Vector((.14,-.99,.04)).normalized();p+=axis*.0045
u=Vector((1,0,.35));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u).normalized();basis=Matrix((u,v,axis)).transposed().to_4x4()
T=Matrix.Translation(p)@basis@Matrix.Diagonal((1.03,.94,.92,1))
before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(R/'modules/waist-clasp-v106.glb'));new=[o for o in s.objects if o not in before];n=0
for o in new:
 if o.type!='MESH':continue
 name=o.name;mw=o.matrix_world.copy();o.parent=None;o.matrix_world=T@mw;o.name='V107 asymmetric subtle decorative waist clasp | '+name
 for c in tuple(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);n+=1
for o in new:
 if o.type!='MESH' and o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
assert n==5
# Source lower medallion is offset to the left of the middle, on a black bezel instead of a bright white disk.
med=s.objects['Lower central belt medallion'];bezel=s.objects['Lower spiral bezel'];O=center(med)
group=[o for o in s.objects if not o.hide_render and o.type in ('MESH','CURVE') and (o.name.startswith('Lower spiral') or o.name.startswith('Lower central belt medallion'))];assert med in group and bezel in group
oldSurf=hit([gt,st],O.x,O.z);newSurf=hit([gt,st],-.038,O.z);assert oldSurf is not None and newSurf is not None
D=Vector((-.038-O.x,newSurf.y-oldSurf.y,0))
dark=bpy.data.materials.new('V107 dark round waist insignia bezel');dark.use_nodes=True;b=dark.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.024,.029,.034,1);b.inputs['Metallic'].default_value=.58;b.inputs['Roughness'].default_value=.36
mats=[]
for o in group:
 M=o.matrix_world.copy();M.translation+=D;o.matrix_world=M
 for i,m in enumerate(o.data.materials):
  if not m or not m.use_nodes:continue
  nd=m.node_tree.nodes.get('Principled BSDF')
  if not nd:continue
  color=nd.inputs['Base Color'].default_value
  mats.append([o.name,m.name,list(color)])
  # Only former bright neutral metal, preserve red spiral and dark core details.
  if o==bezel and max(color[:3])>.12 and max(color[:3])-min(color[:3])<.16:o.data.materials[i]=dark
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v107-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v107.blend'),compress=True)
(R/'waist-offset-study-v107.json').write_text(json.dumps({'replaced_previous_waist_mesh_parts':len(old),'new_independent_Bob_meshes':n,'new_surface_fit':list(p),'lower_insignia_related_pieces':[o.name for o in group],'actual_insignia_offset_mm':[x*1000 for x in D],'previous_materials':mats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V107 actual waist inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.14,-.90,-.37);cam.rotation_euler=(Vector((0,-.014,-.41))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.45;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=900;s.cycles.samples=30;s.render.filepath=str(R/'v107-waist.png');bpy.ops.render.render(write_still=True)
