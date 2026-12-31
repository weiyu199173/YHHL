import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v95.blend'));s=bpy.context.scene
archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00072;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10C '+label+' boot and ankle decorative trim']
 old=s.objects[tag+' V36 continuous fitted real silver toe cap'];upper=s.objects[tag+' V36 new rounded boot | upper'];seam=s.objects[tag+' V36 toe upper fitted dark seam'];silver=old.data.materials[0];dark=seam.data.materials[0]
 before=[old.matrix_world@v.co for v in old.data.vertices]
 dg=bpy.context.evaluated_depsgraph_get();ev=upper.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.transform(bm,matrix=ev.matrix_world,verts=list(bm.verts));ev.to_mesh_clear();bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 # Source toe silver reads as a short independent anterior panel instead of large silver vamp.
 # Use actual evaluated upper shape; trim the silver patch at a more anterior plane.
 for p,n,outer,inner in [(Vector((0,-.109,0)),Vector((0,1,0)),True,False),(Vector((0,0,-1.392)),Vector((0,0,1)),False,True)]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=p,plane_no=n,clear_outer=outer,clear_inner=inner)
 bm.normal_update();bad=[f for f in bm.faces if f.normal.z<-.63]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
 bm.normal_update()
 for v in bm.verts:v.co+=v.normal*.0018
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
 edges=[(e.verts[0].co.copy(),e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
 V=[v.co.copy() for v in bm.verts];count=len(bm.faces);assert count>60,count
 me=bpy.data.meshes.new(tag+' V96R relaid compact actual silver toe panel');bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(me.name,me);col.objects.link(ob);me.materials.append(silver)
 for f in me.polygons:f.use_smooth=True
 so=ob.modifiers.new('Separate costume toe wall','SOLIDIFY');so.thickness=.0014;so.offset=0
 be=ob.modifiers.new('Soft chamfer','BEVEL');be.width=.00053;be.segments=3
 pts=sorted({tuple(round(x,5) for x in p):p for a,b in edges for p in (a,b) if abs(p.y+.109)<.003 and p.z>-1.390}.values(),key=lambda p:p.x)
 if len(pts)>3:tube(tag+' V96R real front toe seam',pts,dark,col)
 hide(old);hide(seam)
 stats[tag]={'before_y_range':[min(p.y for p in before),max(p.y for p in before)],'after_y_range':[min(p.y for p in V),max(p.y for p in V)],'actual_patch_faces':count,'seam_points':len(pts),'unchanged_underlying_boot_upper':True}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v96r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v96r.blend'),compress=True)
(R/'toe-cap-study-v96r.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V96R actual toe panel inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.62,-.82,-1.12);cam.rotation_euler=(Vector((0,-.03,-1.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.42;s.camera=cam;s.render.resolution_x=780;s.render.resolution_y=780;s.cycles.samples=30;s.render.filepath=str(R/'v96r-boot.png');bpy.ops.render.render(write_still=True)
