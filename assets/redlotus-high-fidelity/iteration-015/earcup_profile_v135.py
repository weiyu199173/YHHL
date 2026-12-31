import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v134.blend'));s=bpy.context.scene
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
stats={}
# Preserve actual round Bob earcup case; shrink and slightly move only outer circular 9-part assembly
# so wider silver side crescent and red decorative lens remain visible in side view, per source.
for sg,tag in [(1,'R'),(-1,'L')]:
 col=bpy.data.collections['03 Round headphones and crown decorative cables'];prefix=tag+' independent round earcup | '
 group=[s.objects[prefix+k] for k in ('inner_gasket','disc_housing','arc_segments','arc_bottom','metal_bezel','inner_disc','inner_ring','central_cap','center_recess','center_trim')]
 C=center(s.objects[prefix+'disc_housing']);A=Matrix.Translation(C+Vector((0,.0048,0)))@Matrix.Diagonal((1,.91,.91,1))@Matrix.Translation(-C)
 for o in group:o.matrix_world=A@o.matrix_world
 bpy.context.view_layer.update()
 support=[tree(s.objects[prefix+k]) for k in ('case','silver_crescent','case_outer_trim')]
 def probe(y,z):
  H=[]
  for t in support:
   p,n,k,d=t.ray_cast(Vector((sg*.45,y,z)),Vector((-sg,0,0)))
   if p is not None:H.append(p)
  return max(H,key=lambda p:sg*p.x) if H else None
 changed={};total=0
 for o in list(col.objects):
  if o.hide_render or not o.name.startswith(tag+' V90 ') or not any(k in o.name for k in ('actual fitted side silver crescent surface','side silver panel dark bound','side upper red inset','side lower small red inset')):continue
  inv=o.matrix_world.inverted();count=0;miss=0;mx=0
  # Visually widen the contour footprint through the actual supported case surface. Preserve old local
  # depth ordering and keep independent cosmetic lens/trim on top, not an invented physical device.
  def mappt(p):
   q=p.copy();cy=-.0485;q.y=cy+(p.y-cy)*1.15+.001
   a=probe(q.y,q.z);b=probe(p.y,p.z)
   if a is None or b is None:return None
   q.x=sg*(sg*a.x+max(.0013,sg*(p.x-b.x)))
   return q
  if o.type=='MESH':
   for v in o.data.vertices:
    p=o.matrix_world@v.co;q=mappt(p)
    if q is None:miss+=1;continue
    v.co=inv@q;count+=1;mx=max(mx,(q-p).length)
   o.data.update()
  elif o.type=='CURVE':
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);q=mappt(p)
     if q is None:miss+=1;continue
     v.co=(*(inv@q),1);count+=1;mx=max(mx,(q-p).length)
  changed[o.name]={'actual_supported_points':count,'unsupported_preserved':miss,'max_mm':mx*1000};total+=count
 assert total>300
 stats[tag]={'existing_outer_round_parts':len(group),'outer_radial_scale_yz':.91,'rearward_shift_mm':4.8,'old_disc_center':list(C),'supported_silver_and_lens_points':changed}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.render.filepath='//v135-front.png';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v135.blend'),compress=True)
(R/'earcup-profile-study-v135.json').write_text(json.dumps({'sides':stats,'actual_main_round_case_unchanged':True,'draft_not_accepted':True},indent=2))
