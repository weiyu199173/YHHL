"""Three independent sculpted concentric decorative collar bezels; fit exact existing ring centers."""
import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v253.blend'));arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def mk(name,cx,cz,profile,mat,cols,n=96):
 vs=[(cx+r*math.cos(2*math.pi*j/n),y,cz+r*math.sin(2*math.pi*j/n))for r,y in profile for j in range(n)]
 faces=[]
 for a in range(len(profile)):
  b=(a+1)%len(profile)
  for j in range(n):k=(j+1)%n;faces.append((a*n+j,a*n+k,b*n+k,b*n+j))
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 for p in me.polygons:p.use_smooth=True
 me.materials.append(mat);o=bpy.data.objects.new(name,me)
 for c in cols:c.objects.link(o)
 return o
def mat(name,rgb,metal,rough,coat):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.23
 return m
silver=mat('V254 warm machined collar alloy',(.48,.45,.40),.86,.235,.08)
dark=mat('V254 graphite enamel recessed accent',(.025,.029,.033),.48,.46,.03)
inner=mat('V254 fine satin inner bevel',(.62,.56,.49),.92,.27,.06)
info={}
for i in range(3):
 old=bpy.data.objects[f'V82 collar decorative outside bright ring {i}'];cols=list(old.users_collection);pts=[old.matrix_world@v.co for v in old.data.vertices]
 lo=[min(p[j]for p in pts)for j in range(3)];hi=[max(p[j]for p in pts)for j in range(3)];cx=(lo[0]+hi[0])/2;cz=(lo[2]+hi[2])/2;ro=(hi[0]-lo[0]+hi[2]-lo[2])/4
 radii=[math.hypot(p.x-cx,p.z-cz)for p in pts];ri=max(ro*.58,min(ro*.72,min(radii)));assert ri<ro*.76
 back=hi[1]+.00012;front=lo[1]-.00105
 # Actual recessed annular profile; no surface sticker or texture. Middle band depth .24mm.
 r1=ri+(ro-ri)*.40;r2=ri+(ro-ri)*.68
 profile=[(ro*.98,back),(ro,back-.00025),(ro,front+.00030),(ro*.96,front),(r2+.00007,front),(r2,front+.00023),(r1,front+.00023),(r1-.00007,front),(ri+.00010,front),(ri,front+.00018),(ri,back)]
 main=mk(f'V254 collar bezel {i} machined recessed annulus',cx,cz,profile,silver,cols)
 # Separate dark material insert fits into existing actual recessed band.
 g0=r1+.000025;g1=r2-.000025;gy=front+.00015
 band=mk(f'V254 collar bezel {i} independent enamel inlay',cx,cz,[(g0,gy+.00008),(g1,gy+.00008),(g1,gy),(g0,gy)],dark,cols)
 ir=ri+.000045;orad=ri+.00013
 fine=mk(f'V254 collar bezel {i} independent fine inner trim',cx,cz,[(ir,front+.00013),(orad,front+.00013),(orad,front-.00002),(ir,front-.00002)],inner,cols)
 for c in cols:c.objects.unlink(old)
 arch.objects.link(old);old.hide_render=old.hide_viewport=True
 info[str(i)]={'actual_original_name':old.name,'original_bounds_m':[lo,hi],'original_center_xz_m':[cx,cz],'actual_new_outer_radius_m':ro,'actual_new_inner_radius_m':ri,'actual_new_front_y_m':front,'actual_new_rear_y_m':back,'front_extension_beyond_original_m':lo[1]-front,'actual_recess_depth_m':.00023,'new_independent_objects':[o.name for o in (main,band,fine)],'actual_new_vertices':sum(len(o.data.vertices)for o in (main,band,fine)),'actual_new_polygons':sum(len(o.data.polygons)for o in (main,band,fine)),'old_archived_not_deleted':True}
(R/'collar-rim-study-v254.json').write_text(json.dumps(info,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v254.blend'),compress=True);print(info)
