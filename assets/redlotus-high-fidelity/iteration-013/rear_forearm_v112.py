import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v111.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return V,t
def mat(n,c,r,m):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return q
silver=mat('V112 actual rear satin silver forearm ornamental rail',(.49,.55,.59),.34,.80);dark=mat('V112 dark rear rail perimeter trim',(.028,.033,.039),.43,.44)
def mesh(n,V,F,m,col):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent decorative cuff wall','SOLIDIFY');so.thickness=.00145;so.offset=0
 be=o.modifiers.new('Soft decorative chamfer','BEVEL');be.width=.0004;be.segments=3
 return o
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00072;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 arm=s.objects[tag+' forearm silver shell | inner_shell'];assert not arm.hide_render
 col=next(c for c in arm.users_collection if '08 ' in c.name);V0,tr=tree(arm)
 lo,hi=min(p.z for p in V0),max(p.z for p in V0);lo+=.017;hi-=.019
 xl,xh=min(sg*p.x for p in V0),max(sg*p.x for p in V0)
 def ray(x,z):
  p,n,k,d=tr.ray_cast(Vector((sg*x,.8,z)),Vector((0,-1,0)));return p
 rows=[]
 for j in range(65):
  t=j/64;z=lo+(hi-lo)*t;seg=[];prev=False
  for x in np.linspace(xl-.003,xh+.003,145):
   p=ray(float(x),z)
   if p is None:prev=False;continue
   if not prev:seg.append([])
   seg[-1].append(float(x));prev=True
  if not seg:continue
  S=max(seg,key=len);a,b=S[0],S[-1]
  if b-a<.018:continue
  low=a+(b-a)*(.70+.05*math.sin(math.pi*t));high=a+(b-a)*(.92-.02*math.sin(math.pi*t))
  P=[]
  for i in range(23):
   p=ray(low+(high-low)*i/22,z)
   if p is None:P=[];break
   p.y+=.0026+.0005*math.sin(math.pi*i/22);P.append(p)
  if len(P)==23:rows.append((j,P))
 seg=[]
 for j,P in rows:
  if not seg or j!=seg[-1][-1][0]+1:seg.append([])
  seg[-1].append((j,P))
 S=max(seg,key=len);assert len(S)>45,(tag,len(S))
 V=[p for _,P in S for p in P];F=[]
 for j in range(len(S)-1):
  for i in range(22):
   a=j*23+i;f=(a,a+1,a+24,a+23);F.append(f if sg>0 else tuple(reversed(f)))
 mesh(tag+' V112 source rear actual separate curved silver forearm rail',V,F,silver,col)
 tube(tag+' V112 graphite rear silver forearm rail welt',[P[0]+Vector((0,.0007,0)) for _,P in S],dark,col)
 stats[tag]={'actual_support_rows':len(S),'actual_vertices':len(V),'quad_faces':len(F)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v112-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v112.blend'),compress=True)
(R/'rear-forearm-study-v112.json').write_text(json.dumps({'stats':stats,'actual_rear_shell_fitted':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V112 actual rear forearm inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.68,.96,-.37);cam.rotation_euler=(Vector((.24,-.01,-.40))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.45;s.camera=cam
s.render.resolution_x=800;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v112-forearm.png');bpy.ops.render.render(write_still=True)
