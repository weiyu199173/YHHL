import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v58.blend'));s=bpy.context.scene
body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
def delta(p):
 x,y,z=p;X=abs(x)
 if not -.67<z<-.05 or X>.185:return Vector()
 side=smooth((.182-X)/.035)
 # Real local fit: curved jacket chest profile rather than a nearly flat anterior slab.
 chest=g(z,-.159,.076)*g(X,.063,.060)*smooth((-.020-y)/.065)*side
 waist=g(z,-.365,.065)*side
 hips=g(z,-.546,.075)*smooth((.183-X)/.035)
 dx=-x*(.065*waist+.025*hips)
 dy=-.0095*chest-y*.035*waist
 # Delicate posterior hip shaping without flattening posterior anatomy.
 dy-=.0032*g(z,-.550,.067)*smooth((y-.036)/.055)*side
 return Vector((dx,dy,0))
def ctr(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def field_mesh(o):
 inv=o.matrix_world.inverted();n=0;mx=0;s=0
 for v in o.data.vertices:
  p=o.matrix_world@v.co;d=delta(p)
  if d.length<.000035:continue
  v.co=inv@(p+d);n+=1;mx=max(mx,d.length);s+=d.length
 o.data.update();return [n,mx*1000,s/max(1,n)*1000]
core={o.name:field_mesh(o) for o in [body,shell]}
# Apply same smooth coordinate map to connected flexible equipment seams and straps. Rigid decoration uses only local translation, no distortions.
flex_terms=('zipper','harness band','harness strap','seam','binding','waist belt','fitted waist','diagonal front waist panel','waistband panel','rear spine frame','jacket','decorative cable')
moved=[];deformed=[];processed=set()
cols=[c for c in bpy.data.collections if c.name.startswith(('04 Neck','05 Torso','06 ','V51 sculpted','10A '))]
for c in cols:
 for o in c.objects:
  if o in processed or o.hide_render or o in (body,shell) or o.type not in ('CURVE','MESH'):continue
  processed.add(o);p=ctr(o)
  if o.type=='CURVE':
   inv=o.matrix_world.inverted();n=0
   for sp in o.data.splines:
    if sp.type!='POLY':continue
    for v in sp.points:
     q=o.matrix_world@Vector(v.co[:3]);d=delta(q)
     if d.length>.00005:v.co=(*(inv@(q+d)),1);n+=1
   if n:deformed.append((o.name,n))
  elif any(k in o.name.lower() for k in flex_terms):
   if o.data.users>1:o.data=o.data.copy()
   r=field_mesh(o)
   if r[0]:deformed.append((o.name,r[0]))
  else:
   d=delta(p)
   if d.length>.0001:
    m=o.matrix_world.copy();m.translation+=d;o.matrix_world=m;moved.append((o.name,d.length*1000))
# V24 central black suit seems too wide in the source comparison. Narrow the actual painted costume boundary on the body + high-poly shell.
redcounts={}
for o in (body,shell):
 a=o.data.color_attributes.get('CostumeColor');n=0
 for v in o.data.vertices:
  x,y,z=v.co;X=abs(x)
  if not (-.66<z<-.483 and X<.14 and y<-.025):continue
  # Red garment remains continuous around the central dark taper; keep darkest center and black seam.
  boundary=-.651+.145*smooth(X/.122)
  weight=smooth((boundary-z)/.020)*smooth((X-.027)/.028)*smooth((-.025-y)/.035)*smooth((z+.66)/.020)*smooth((-.483-z)/.012)
  c=Vector(a.data[v.index].color[:3]);target=Vector((.305,.0095,.020))
  if weight>.08 and c.x<.24:a.data[v.index].color=(*(c.lerp(target,min(.84,weight))),1);n+=1
 redcounts[o.name]=n
# Do not resize independent raised dark panel alone (would float). Refit it with actual evaluated garment surface.
panel=s.objects.get('V24 independent dark angled front waist panel')
if panel and not panel.hide_render:
 from mathutils.bvhtree import BVHTree
 dg=bpy.context.evaluated_depsgraph_get();ev=shell.evaluated_get(dg);me=ev.to_mesh();tr=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
 inv=panel.matrix_world.inverted();pn=0
 for v in panel.data.vertices:
  p=panel.matrix_world@v.co;xx=p.x*.84;h,n,k,d=tr.ray_cast(Vector((xx,-1,p.z)),Vector((0,1,0)))
  if h is not None:v.co=inv@(h+Vector((0,-.003,0)));pn+=1
 panel.data.update()
else:pn=0
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v59-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v59.blend'),compress=True)
(R/'silhouette-study-v59.json').write_text(json.dumps({'core_deformed':core,'attached_flexible_meshes_curves':deformed,'moved_independent_rigid_decorations':moved,'fitted_dark_front_panel_vertices':pn,'recolored_existing_garment_vertices':redcounts,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V59 actual torso profile inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.99,-.58,-.26);cam.rotation_euler=(Vector((0,-.012,-.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.79;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1050;s.cycles.samples=38;s.render.filepath=str(R/'v59-torso.png');bpy.ops.render.render(write_still=True)
