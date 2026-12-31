import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v96r.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];arch=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if arch not in o.users_collection:arch.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=arch:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r,m,em=0):
 x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return x
silver=mat('V97R satin silver source-shaped side calf armor',(.43,.48,.53),.37,.72)
dark=mat('V97R shadow graphite side gasket',(.028,.034,.041),.43,.48);edge=mat('V97R muted polished silver outer edge',(.52,.57,.61),.31,.82);red=mat('V97R small red cosmetic side detail',(.76,.006,.012),.25,.16,1.6)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def mesh(n,V,F,m,c,thick,bev):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('real separate molded panel thickness','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('rounded side trim','BEVEL');be.width=bev;be.segments=3
 return o
bt=tree(body);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10B '+label+' knee & shin shell']
 hidden=[]
 for o in list(col.objects):
  if o.hide_render:continue
  if any(k in o.name for k in ('V79 distinct black side support gasket','V79 source angled upper and narrow anterior silver calf shape','V79 actual upper silver hem','V79 low lateral dark rim','V79 low lateral small red detail')):
   hide(o);hidden.append(o.name)
 trees=[bt]+[tree(o) for o in col.objects if not o.hide_render and o.type=='MESH' and any(k in o.name for k in ('shin guard | core','shin guard | panel','shin guard | outer_side'))]
 def at(y,z):
  hits=[]
  for tr in trees:
   p,n,k,d=tr.ray_cast(Vector((sg*.8,y,z)),Vector((-sg,0,0)))
   if p is not None and .008<sg*p.x<.22:hits.append(p)
  return max(hits,key=lambda p:sg*p.x) if hits else None
 keys=[(-1.247,-.044,-.016),(-1.224,-.046,-.014),(-1.20,-.048,-.010),(-1.165,-.050,-.001),(-1.14,-.051,.010),(-1.112,-.051,.018),(-1.083,-.050,.026),(-1.053,-.048,.037),(-1.025,-.041,.041)]
 zs=np.linspace(keys[0][0],keys[-1][0],65);N=37;rows=[];support=[]
 for j,z0 in enumerate(zs):
  lo=float(np.interp(z0,[k[0] for k in keys],[k[1] for k in keys]));hi=float(np.interp(z0,[k[0] for k in keys],[k[2] for k in keys]));row=[]
  for i,y in enumerate(np.linspace(lo,hi,N)):
   t=i/(N-1);z=float(z0+.024*(t-.5)*smooth((z0+1.10)/.075));p=at(float(y),z)
   if p is not None:row.append((float(y),z,sg*p.x))
   else:row.append((float(y),z,None))
  hits=[a for y,z,a in row if a is not None]
  assert hits,(tag,j)
  support.append(max(hits));rows.append(row)
 # envelope not less than actual underlying sampled support; smooth over adjacent rows and slightly rounded across.
 E=[max(support[max(0,i-3):min(len(support),i+4)])+.0034 for i in range(len(support))]
 for k in range(3):
  Q=E.copy()
  for i in range(1,len(E)-1):Q[i]=max(support[i]+.0034,.25*E[i-1]+.5*E[i]+.25*E[i+1])
  E=Q
 
 # Smooth across real sampled surface support instead of floating planar row maximum.
 H=np.array([[float(h) if h is not None else support[j] for y,z,h in row] for j,row in enumerate(rows)])
 smoothH=H.copy()
 for k in range(5):
  X=np.pad(smoothH,((1,1),(1,1)),mode='edge');smoothH=(4*X[1:-1,1:-1]+X[:-2,1:-1]+X[2:,1:-1]+X[1:-1,:-2]+X[1:-1,2:])/8
 V=[];B=[];dist=[]
 for j,row in enumerate(rows):
  for i,(y,z,h) in enumerate(row):
   t=i/(N-1);x=max((h if h is not None else H[j,i])+.0044, .73*float(smoothH[j,i])+.27*E[j]+.0044)+.0014*math.sin(math.pi*t)**.90;V.append(Vector((sg*x,y,z)));B.append(Vector((sg*(x-.0024),y,z)))
   if h is not None:dist.append(x-h)
 F=[[j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i] for j in range(len(zs)-1) for i in range(N-1)]
 mesh(tag+' V97R distinct black side support gasket',B,F,dark,col,.0024,.00065);panel=mesh(tag+' V97R source angled upper and narrow anterior silver calf shape',V,F,silver,col,.0027,.0007)
 # Real fitted upper edge trim following angled actual outline.
 P=V[-N:];cu=bpy.data.curves.new(tag+' V97R actual upper silver hem','CURVE');cu.dimensions='3D';cu.bevel_depth=.0009;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*(p+Vector((sg*.0007,0,0))),1)
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o);cu.materials.append(edge)
 # Source's lower black lateral panel has a small red inset ornament. Fit it to actual underlying black side, outside silver front rail.
 p=at(.035,-1.155)
 if p is not None:
  for name,dy,dz,off,m in [('dark rim',.008,.010,.002,dark),('small red detail',.0048,.0058,.0038,red)]:
   vv=[];ff=[];c=p+Vector((sg*off,0,0))
   for a in range(48):ang=math.tau*a/48;vv.append((c.x,c.y+dy*math.cos(ang),c.z+dz*math.sin(ang)))
   ff=[tuple(range(48))];mesh(tag+' V97R low lateral '+name,vv,ff,m,col,.0016,.00045)
 stats[tag]={'old_side_ornaments_hidden':hidden,'surface_rows':len(rows),'actual_supported_samples':len(dist),'mesh_faces':len(F),'min_sampled_outward_clearance_mm':round(1000*min(dist),3)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v97r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v97r.blend'),compress=True)
(R/'shin-profile-study-v97r.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V97R actual lower leg side inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(1.15,-.33,-1.15);cam.rotation_euler=(Vector((0,0,-1.20))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.58;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v97r-shins.png');bpy.ops.render.render(write_still=True)
