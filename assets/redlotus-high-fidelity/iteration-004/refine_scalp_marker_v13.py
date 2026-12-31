import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v12.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit');hair=s.objects.get('Auburn ponytail hair cards')
col=bpy.data.collections.new('V13 scalp surface micro-hair and distinct temple adornment');s.collection.children.link(col)
def worldtree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];F=[tuple(p.vertices) for p in me.polygons];t=BVHTree.FromPolygons(V,F,all_triangles=False);ev.to_mesh_clear();return t
dg=bpy.context.evaluated_depsgraph_get();ht=worldtree(hair,dg);bt=worldtree(body,dg)
def top_hit(x,y):
 hits=[]
 for tree in [ht,bt]:
  p,n,k,d=tree.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)))
  if p is not None and p.z>.218:hits.append(p)
 return max(hits,key=lambda p:p.z) if hits else None
def front(x,z,off=.0015):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p+n*off if p is not None and p.y<-.025 else None
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
hairm=[mat('V13 visibly fine dark-wine scalp fiber '+str(i),c,.43) for i,c in enumerate([(.016,.004,.009),(.027,.007,.015),(.044,.012,.025),(.064,.018,.035),(.023,.006,.013)])]
for m in hairm:
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Anisotropic'].default_value=.58
random.seed(860)
# Top scalp coverage following actual hair card and head surfaces. Fine individual waves remain safely in scalp region,
# with a slight side-part and no face pixels or image-projection textures.
count=0
for k in range(18):
 cu=bpy.data.curves.new('V13 fine brushback crown tress %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000031;cu.bevel_resolution=1
 for m in hairm:cu.materials.append(m)
 for i in range(155):
  dx=random.uniform(-.003,.003);dy=random.uniform(-.002,.002);h=random.uniform(.0011,.0032);u=(k+.5)/18
  pts=[]
  for j in range(50):
   t=j/49
   # starts behind the hairline, sweeps diagonally toward rear gathered part.
   x=(-.058+.113*u)*(1-.56*t)+.022*math.sin(math.pi*t)*(0.5-u)+dx
   y=-.079+.151*t+dy
   p=top_hit(x,y)
   if p is not None:pts.append(p+Vector((0,0,h+.002*math.sin(math.pi*t))))
  if len(pts)<15:continue
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(hairm));count+=1
  for j,(q,p) in enumerate(zip(sp.points,pts)):q.co=(*p,1);q.radius=max(.06,1-j/(len(pts)-1)*.78)
 o=bpy.data.objects.new(cu.name,cu);col.objects.link(o)
# rewrite only the short cheek marking as smooth, thin separated actual glowing strokes.
for o in s.objects:
 if o.name in ('Cheek cyan mark','Independent cheek marking'):o.hide_render=True;o.hide_viewport=True
cyan=mat('V13 cool cyan cheek ornamental accent',(.035,.56,.70),.32,.18,.85);steel=mat('V13 polished tiny ornament rim',(.57,.62,.67),.26,.86);black=mat('V13 graphite temple ornament casing',(.018,.024,.030),.34,.63);red=mat('V13 small scarlet status inlay',(.52,.008,.018),.25,.45,.55)
def tube(n,pts,r,m):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for q,p in zip(sp.points,pts):q.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m)
for seg,(lo,hi) in enumerate([(.149,.157),(.160,.165)]):
 pts=[]
 for j in range(16):
  t=j/15;pts.append(front(.057+.003*t,lo+(hi-lo)*t,.0021))
 tube('Independent curved cheek cyan accent '+str(seg),pts,.00070,cyan)
# exact visibility: left temple ornament is separate, with micro insert and two silver marks; locate on top of hair
# only at upper temple, never eye. The old box was buried under the original hair strip.
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,sz,m,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=sz;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Micro radius','BEVEL');be.width=min(sz)*.20;be.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p,rotation=(math.pi/2,0,0));o=put(bpy.context.object,n,m);be=o.modifiers.new('Rim','BEVEL');be.width=min(d*.2,.0008);be.segments=3;return o
# use actual front hair-card surface as a mount, but add clear space for thin swept fibers.
p,n,k,d=ht.ray_cast(Vector((-.062,-1,.220)),Vector((0,1,0)))
if p is not None:
 p.y-=.011
 box('Asymmetric temple dark layered cover',p,(.018,.010,.022),black,-.16)
 box('Temple cover brushed silver flange',p+Vector((0,-.006,.005)),(.014,.003,.006),steel,-.16)
 for i,(x,z) in enumerate([(-.004,-.004),(.003,.001),(.003,-.006)]):box('Temple tiny white inlaid marker '+str(i),p+Vector((x,-.008,z)),(.003,.0015,.0035),steel,-.16)
 disk('Temple red pinpoint',p+Vector((-.005,-.008,-.007)),.0016,.002,red)
# Distinct material texture on collar black fabric and red shell; still all generated, no raw references.
for m in bpy.data.materials:
 if m.use_nodes and 'collar' in m.name.lower():
  nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
  if b and ('flexible' in m.name.lower() or 'leather' in m.name.lower()):
   tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=740;tex.inputs['Detail'].default_value=2.2;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],tex.inputs['Vector']);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.15;bu.inputs['Distance'].default_value=.00021;nt.links.new(tex.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
# Pack exact approved CC0 texture sources; note no final visual acceptance.
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(im.packed_file for im in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.resolution_x=1100;s.render.resolution_y=1600;s.render.filepath='//v13-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v13.blend'),compress=True)
(R/'scalp-study-v13.json').write_text(json.dumps({'additional_fitted_scalp_fibers':count,'cheek_mark_segments':2,'new_collection_objects':len(col.objects),'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.065,-.96,.197),(0,-.025,.132))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1100;s.render.resolution_y=1320;s.cycles.samples=64
  for o in s.objects:
   if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.86;o.location.x-=.45
   if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.70
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v13-'+name+'.png'));bpy.ops.render.render(write_still=True)
