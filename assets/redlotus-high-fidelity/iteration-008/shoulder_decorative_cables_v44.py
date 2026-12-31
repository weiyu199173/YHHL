import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v43.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def mat(n,c,r=.35,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
silver=mat('V44 satin flexible silver ornamental cable',(.42,.49,.56),.31,.76);black=mat('V44 dark flexible purely ornamental cable',(.016,.022,.029),.48,.17);red=mat('V44 muted red ornamental terminal accent',(.30,.010,.021),.33,.52)
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def nearest(P,trees):
 hits=[]
 for tr in trees:
  p,n,k,d=tr.find_nearest(Vector(P))
  if p is not None:hits.append((d,p+n*.002))
 assert hits
 return min(hits,key=lambda v:v[0])[1]
def curve(n,guide,r,ma,col):
 G=[Vector(p) for p in guide];P=[]
 for i in range(len(G)-1):
  a,b,c,d=G[max(0,i-1)],G[i],G[i+1],G[min(len(G)-1,i+2)]
  for j in range(16):
   t=j/16;P.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 P.append(G[-1])
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
 return o
def ring(n,p,axis,ma,col):
 bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=10,location=p,major_radius=.0033,minor_radius=.0008);o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();o.data.materials.append(ma)
bt=tree(body);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament']
 shoulder=[bt];elbow=[bt];forearm=[]
 for o in s.objects:
  if o.hide_render or o.type!='MESH' or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('V20 detachable layered red shoulder | upper_scarlet','V28 fitted angular shoulder scarlet face')):shoulder.append(tree(o))
  if 'V28 independent red elbow ornamental cap | scarlet_convex' in o.name:elbow.append(tree(o))
  if 'forearm silver shell | inner_shell' in o.name:forearm.append(tree(o))
 assert forearm
 def p(x,y,z,trees):return nearest((sg*x,y,z),trees)
 guides=[
  ('silver upper shoulder curved sweep',silver,.00165,[p(.165,-.054,-.066,shoulder),(sg*.210,-.081,-.104),(sg*.234,-.063,-.146),(sg*.234,-.020,-.195),p(.229,-.017,-.232,elbow)]),
  ('dark rear sleeve free decorative arc',black,.0021,[p(.172,.049,-.084,shoulder),(sg*.216,.076,-.117),(sg*.241,.087,-.166),(sg*.246,.064,-.222),p(.233,.025,-.249,elbow)]),
  ('small silver elbow round ornamental arc',silver,.0015,[p(.235,-.028,-.234,elbow),(sg*.276,-.028,-.225),(sg*.284,.004,-.248),(sg*.259,.023,-.279),p(.230,.006,-.298,forearm)])
 ]
 # Replace only the earlier straight simplified shoulder-to-elbow silver lead where it conflicts; old source geometry remains in archive.
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' ') or o.type!='CURVE':continue
  if 'flexible chest cable' in o.name:continue
  if 'side arm' in o.name.lower() and 'cable' in o.name.lower():
   if archive not in o.users_collection:archive.objects.link(o)
   for c in tuple(o.users_collection):
    if c!=archive:c.objects.unlink(o)
   o.hide_render=True;o.hide_viewport=True
 for i,(n,ma,r,g) in enumerate(guides):
  curve(tag+' V44 '+n,g,r,ma,col)
  if i!=1:
   ring(tag+' V44 decorative end trim start '+str(i),g[0],Vector(g[1])-Vector(g[0]),red if i==2 else silver,col)
   ring(tag+' V44 decorative end trim end '+str(i),g[-1],Vector(g[-2])-Vector(g[-1]),silver,col)
 stats[tag]={'actual_curved_decorative_paths':len(guides),'actual_visual_end_trim_rings':4}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v44-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v44.blend'),compress=True)
(R/'arm-cable-study-v44.json').write_text(json.dumps({'sides':stats,'actual_nearest_surface_anchor_points':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V44 actual upper body inspection');cam=bpy.data.objects.new('V44 actual upper body inspection',d);s.collection.objects.link(cam);cam.location=(.65,-1.0,.1);cam.rotation_euler=(Vector((0,-.025,-.22))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.77;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=36;s.render.filepath=str(R/'v44-upper.png');bpy.ops.render.render(write_still=True)
