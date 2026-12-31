import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v108.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];t=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return V,t
def mat(n,c,r,m):
 ma=bpy.data.materials.new(n);ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;return ma
silver=mat('V109R top shoulder silver inset satin alloy',(.57,.61,.64),.33,.79);dark=mat('V109R graphite upper shoulder decorative welt',(.022,.026,.033),.45,.35)
def mesh(n,V,F,m,col):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent cosmetic upper panel','SOLIDIFY');so.thickness=.0016;so.offset=-.1
 be=o.modifiers.new('Soft inset perimeter','BEVEL');be.width=.00045;be.segments=3
 return o
def tube(n,P,m,col):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.00076;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(n,cu);col.objects.link(ob);cu.materials.append(m)
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['07 '+label+' shoulder, sleeve & elbow ornament'];cap=next(o for o in col.objects if not o.hide_render and o.name.startswith(tag+' V46 arched asymmetric layered shoulder | upper_scarlet_sculpt'))
 V0,t0=tree(cap);lo,hi=min(sg*p.x for p in V0),max(sg*p.x for p in V0)
 trees=[t0]
 for o in col.objects:
  if not o.hide_render and o.type=='MESH' and o!=cap and (o.name.startswith(tag+' V46 arched asymmetric layered shoulder | ') or o.name.startswith(tag+' V94 truly face-visible crescent ')):
   _,t=tree(o);trees.append(t)
 def ray(x,y):
  hits=[]
  for t in trees:
   p,n,k,d=t.ray_cast(Vector((x,y,.30)),Vector((0,0,-1)))
   if p is not None:hits.append(p)
  return max(hits,key=lambda p:p.z) if hits else None
 # A real fitted short transverse satin plate on the top of the source-style red shoulder cap.
 # Sample actual topmost shell, not a guessed plane; reserve full contiguous strips.
 rows=[]
 for j in range(67):
  t=j/66;xx=lo+(hi-lo)*(.13+.56*t)
  yvals=[p.y for p in V0 if abs(sg*p.x-xx)<.006];assert yvals
  sample=np.linspace(min(yvals),max(yvals),91);segs=[];valid=False
  for y in sample:
   p=ray(sg*xx,float(y))
   if p is None:valid=False;continue
   if not valid:segs.append([])
   segs[-1].append(float(y));valid=True
  if not segs:continue
  S=max(segs,key=len)
  if S[-1]-S[0]<.022:continue
  mid=(S[0]+S[-1])*.5;w=min(.013,(S[-1]-S[0])*.24)*(.87+.13*math.sin(math.pi*t))
  row=[]
  for i in range(31):
   y=mid+w*(2*i/30-1)
   q=ray(sg*xx,y)
   if q is None:row=[];break
   q.z+=.0034+.0005*math.sin(math.pi*i/30);row.append(q)
  if len(row)==31:rows.append((j,row))
 S=[]
 for j,row in rows:
  if not S or j!=S[-1][-1][0]+1:S.append([])
  S[-1].append((j,row))
 S=max(S,key=len);assert len(S)>=18,(tag,len(S))
 P=[q for _,row in S for q in row];F=[]
 for j in range(len(S)-1):
  for i in range(30):
   a=j*31+i;f=(a,a+1,a+32,a+31);F.append(f if sg>0 else tuple(reversed(f)))
 mesh(tag+' V109R actual topmost shell fitted shoulder silver plate',P,F,silver,col)
 for i in (0,-1):tube(tag+' V109R actual upper panel narrow dark welt '+str(i),[row[i]+Vector((0,0,.0005)) for _,row in S],dark,col)
 stats[tag]={'actual_supported_rows':len(S),'actual_vertices':len(P),'actual_quad_faces':len(F)}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v109r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v109r.blend'),compress=True)
(R/'shoulder-top-study-v109r.json').write_text(json.dumps({'stats':stats,'actual_topmost_surface_support':'all visible overlapping upper shoulder decoration meshes','draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V109R actual upper shoulder inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.54,-1.0,.20);cam.rotation_euler=(Vector((0,-.02,-.13))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.58;s.camera=cam
s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=30;s.render.filepath=str(R/'v109r-shoulder.png');bpy.ops.render.render(write_still=True)
