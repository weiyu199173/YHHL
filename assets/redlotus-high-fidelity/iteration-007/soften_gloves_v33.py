import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v32.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
# Restore a relaxed inward hand roll, less square-on than previous full dorsal view. Only the already recovered hand region.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def warp(P,sg):
 p=Vector(P);c=Vector((sg*.2739631028,-.0383236573,-.5472935671))
 w=smooth((-.537-p.z)/.055);angle=sg*math.radians(23)*w
 q=c+Matrix.Rotation(angle,3,'Z')@(p-c)
 curl=.0048*smooth((-.615-p.z)/.073)
 q+=Vector((-sg*.27,.96,0))*curl
 return q
nbody=0
for v in body.data.vertices:
 x,y,z=v.co
 if abs(x)>.195 and -.755<z<-.537:
  q=warp(v.co,1 if x>0 else -1)
  if (q-v.co).length>.00005:nbody+=1
  v.co=q
body.data.update()
# Existing new V32 independent panels receive identical anatomical pose and actual nearest-surface refinement, not merged.
for o in s.objects:
 if o.type!='MESH' or not o.name.startswith(('R V32','L V32')):continue
 sg=1 if o.name.startswith('R ') else -1
 inv=o.matrix_world.inverted()
 for v in o.data.vertices:v.co=inv@warp(o.matrix_world@v.co,sg)
 o.data.update()
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh()
bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
counts={}
# Preserve each separate plate; remove tiny detached accidental surface islands if present, round boundaries in 3D
# and reproject onto the recovered glove surface. Source existing body remains untouched.
for o in list(s.objects):
 if o.type!='MESH' or not o.name.startswith(('R V32','L V32')) or o.hide_render:continue
 bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();seen=set();groups=[]
 for face in bm.faces:
  if face in seen:continue
  stack=[face];seen.add(face);g=[]
  while stack:
   f=stack.pop();g.append(f)
   for e in f.edges:
    for x in e.link_faces:
     if x not in seen:seen.add(x);stack.append(x)
  groups.append(g)
 bad=[f for g in groups if len(g)<3 for f in g]
 if bad and len(bad)<len(bm.faces):bmesh.ops.delete(bm,geom=bad,context='FACES')
 # Boundary smoothing restricted to neighboring boundary vertices and projected onto actual body.
 inv=o.matrix_world.inverted()
 for _ in range(4 if 'dorsal scarlet glove plate' in o.name else 3):
  moves=[]
  for v in bm.verts:
   if not v.is_boundary:continue
   ns=[e.other_vert(v) for e in v.link_edges if e.is_boundary]
   if len(ns)!=2:continue
   q=v.co.lerp((ns[0].co+ns[1].co)/2,.34)
   p,n,k,d=bt.find_nearest(o.matrix_world@q)
   if p is not None and d<.012:moves.append((v,inv@(p+n*.00175)))
  for v,q in moves:v.co=q
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
 # A real subdivided high-poly surface follows the actual hand through live shrink-wrap; solidify and fine chamfer remain.
 for m in list(o.modifiers):
  if m.type in ('SOLIDIFY','BEVEL'):o.modifiers.remove(m)
 su=o.modifiers.new('V33 genuine rounded high-poly surface','SUBSURF');su.levels=1;su.render_levels=2
 sw=o.modifiers.new('V33 follow actual restored finger surface','SHRINKWRAP');sw.target=body;sw.wrap_method='NEAREST_SURFACEPOINT';sw.wrap_mode='ABOVE_SURFACE';sw.offset=.00165
 so=o.modifiers.new('Independent thin panel wall','SOLIDIFY');so.thickness=.0011;so.offset=0
 be=o.modifiers.new('Rounded fine edge','BEVEL');be.width=.00035;be.segments=3
 counts[o.name]={'mesh_faces':len(o.data.polygons),'removed_tiny_island_faces':len(bad)}
# New fitting remains independently editable. Same full scene rig and default front camera.
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v33-front.png'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v33.blend'),compress=True)
(R/'glove-study-v33.json').write_text(json.dumps({'reposed_hand_vertices':nbody,'independent_panel_count':len(counts),'source_anatomical_basis_preserved':True,'panel_details':counts,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V33 experimental hand camera');cam=bpy.data.objects.new('V33 experimental hand camera',d);s.collection.objects.link(cam);p=Vector((-.27,-.90,-.613));cam.location=p;cam.rotation_euler=(Vector((-.27,-.025,-.613))-p).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.24;s.camera=cam;s.render.resolution_x=700;s.render.resolution_y=900;s.cycles.samples=32;s.render.filepath=str(R/'v33-hand.png');bpy.ops.render.render(write_still=True)
