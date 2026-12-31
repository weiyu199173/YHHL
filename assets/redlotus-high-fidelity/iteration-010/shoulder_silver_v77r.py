import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v76.blend'));s=bpy.context.scene;arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
m=bpy.data.materials.new('V77R continuous satin silver shoulder decorative binding');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.55,.62,.66,1);b.inputs['Metallic'].default_value=.88;b.inputs['Roughness'].default_value=.29
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];cap=next(o for o in col.objects if o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'))
 P=[cap.matrix_world@v.co for v in cap.data.vertices];xx=[sg*p.x for p in P];xmin,xmax=min(xx),max(xx)
 dg=bpy.context.evaluated_depsgraph_get();ev=cap.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
 stats[tag]=[]
 for side,label2 in [(-1,'front'),(1,'rear')]:
  anchors=[]
  for x in np.linspace(xmin+.006,xmax-.007,11):
   near=[p for p in P if abs(sg*p.x-x)<.007]
   if not near:continue
   yy=np.array([side*p.y for p in near]);e=float(np.percentile(yy,83));top=[p for p in near if side*p.y>=e]
   # Median along the bright upper edge avoids a single pointed distorted lower polygon.
   z=float(np.percentile([p.z for p in top],70));y=float(np.percentile([p.y for p in top],50))
   anchors.append(Vector((sg*float(x),y+side*.0015,z+.0013)))
  assert len(anchors)>6
  sm=[]
  for i,p in enumerate(anchors):
   Q=anchors[max(0,i-1):min(len(anchors),i+2)];v=sum(Q,Vector())/len(Q);v.x=p.x;sm.append(v)
  path=[cat(sm[max(0,i-1)],sm[i],sm[i+1],sm[min(len(sm)-1,i+2)],j/10) for i in range(len(sm)-1) for j in range(10)]+[sm[-1]]
  # Ensure continuous curve stays exterior where a sampled path is inside the actual upper cap. Smooth correction, never fragmented strip.
  adj=[]
  for p in path:
   q,n,i,d=bt.find_nearest(p);sd=(p-q).dot(n) if q is not None else .005
   adj.append(n*max(0,min(.004,.0013-sd)) if q is not None else Vector())
  for i,p in enumerate(path):
   D=adj[max(0,i-3):min(len(adj),i+4)];path[i]=p+sum(D,Vector())/len(D)
  cu=bpy.data.curves.new(tag+' V77R genuinely continuous silver '+label2+' shoulder rolled hem','CURVE');cu.dimensions='3D';cu.bevel_depth=.00165;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
  for j,(p,v) in enumerate(zip(path,sp.points)):v.co=(*p,1);v.radius=.65+.35*math.sin(math.pi*j/(len(path)-1))**.55
  ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);cu.materials.append(m)
  stats[tag].append({'anchor_count':len(anchors),'smooth_actual_curve_points':len(path)})
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v77r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v77r.blend'),compress=True)
(R/'shoulder-silver-study-v77r.json').write_text(json.dumps({'sides':stats,'rejected_previous_fragmented_silver_ribbon':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V77R real upper shoulder inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.54,-1.0,.12);cam.rotation_euler=(Vector((0,-.02,-.15))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.62;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=28;s.render.filepath=str(R/'v77r-shoulder.png');bpy.ops.render.render(write_still=True)
