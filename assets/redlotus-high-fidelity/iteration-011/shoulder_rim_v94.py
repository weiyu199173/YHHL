import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v93r.blend'));s=bpy.context.scene;archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
silver=bpy.data.materials['V93 fitted actual shoulder satin silver decorative plate'];dark=bpy.data.materials['V93 dark shoulder welt decorative trim']
def shell(n,V,F,m,col):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Separate decorative layer','SOLIDIFY');so.thickness=.0011;so.offset=0
 be=o.modifiers.new('Soft silver edge','BEVEL');be.width=.00036;be.segments=3
 return o
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00065;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];cap=next(o for o in col.objects if o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'))
 # Remove short, visually broken experiment strips. Leave actual arched scarlet cap and independent lower red pieces.
 hidden=[]
 for o in list(col.objects):
  if o.name.startswith(tag+' V93 actual fitted ') or o.name.startswith(tag+' V93 narrow welt '):
   hidden.append(o.name);hide(o)
 bt=tree(cap);P=[cap.matrix_world@v.co for v in cap.data.vertices];lo=min(sg*p.x for p in P);hi=max(sg*p.x for p in P)
 counts={}
 for sid,lbl in [(-1,'front'),(1,'back')]:
  S=[]
  for j in range(73):
   t=j/72;xx=lo+(hi-lo)*(.07+.86*t);Q=[p for p in P if abs(sg*p.x-xx)<.009]
   if not Q:continue
   zlo,zhi=min(p.z for p in Q),max(p.z for p in Q)
   def ray(z):
    p,n,k,d=bt.ray_cast(Vector((sg*xx,sid*.6,z)),Vector((0,-sid,0)))
    return p
   seg=[];last=False
   for zz in np.linspace(zlo-.004,zhi+.005,110):
    z=ray(float(zz))
    if z is None:last=False;continue
    if not last:seg.append([])
    seg[-1].append(float(zz));last=True
   if not seg:continue
   Z=max(seg,key=len);a,b=Z[0],Z[-1]
   if b-a<.008:continue
   # Choose real visible cap ribbon just above rolled lower lip. Taper at outer/inner ends.
   width=(.16+.05*math.sin(math.pi*t))*(b-a);base=a+.22*(b-a)
   row=[]
   for i in range(11):
    z=base+width*i/10;p=ray(z)
    if p is None:row=[];break
    p.y+=sid*.0028;p.z+=.00035;row.append(p)
   if len(row)==11:S.append((j,row))
  # Separate only contiguous real supported spans, not arbitrary bridge across missing surfaces.
  seg=[]
  for j,row in S:
   if not seg or j!=seg[-1][-1][0]+1:seg.append([])
   seg[-1].append((j,row))
  S=max(seg,key=len);assert len(S)>=35,(tag,lbl,len(S))
  V=[p for _,row in S for p in row];F=[]
  for j in range(len(S)-1):
   for i in range(10):
    a=j*11+i;f=(a,a+1,a+12,a+11);F.append(f if sg*sid>0 else tuple(reversed(f)))
  shell(tag+' V94 truly face-visible crescent '+lbl,V,F,silver,col);counts[lbl]=len(V)
  tube(tag+' V94 actual lower silver crescent welt '+lbl,[row[0]+Vector((0,sid*.0005,0)) for _,row in S],dark,col)
 stats[tag]={'actual_supported_ribbon_vertices':counts,'hidden_short_v93r_trim':hidden}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v94-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v94.blend'),compress=True)
(R/'shoulder-rim-study-v94.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V94 actual upper shoulder inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.54,-1.0,.12);cam.rotation_euler=(Vector((0,-.02,-.15))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.62;s.camera=cam
s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v94-shoulder.png');bpy.ops.render.render(write_still=True)
