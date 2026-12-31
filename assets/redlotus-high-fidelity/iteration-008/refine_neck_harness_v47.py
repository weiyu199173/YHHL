import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v46.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];neck=bpy.data.collections['04 Neck collar and circular ornaments'];torso=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r=.4,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
leather=mat('V47 fitted neck black flexible leather',(.015,.020,.026),.54,.10);rubber=mat('V47 dark ribbed shoulder harness',(.019,.022,.027),.43,.15);steel=mat('V47 subtle satin collar narrow trim',(.25,.29,.32),.36,.77);dark=mat('V47 graphite rubber collar rib',(.031,.037,.047),.42,.31)
def mesh(n,V,F,m,col,thick=0,bev=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if thick:so=o.modifiers.new('Independent flexible wall','SOLIDIFY');so.thickness=thick;so.offset=0
 if bev:be=o.modifiers.new('Fine rounded edge','BEVEL');be.width=bev;be.segments=3
 return o
def tube(n,P,r,m,col,cyc=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Remove actual broad lower neck study and old perimeter ribs; preserve original double round decorations and upper case.
hidden=[]
for o in list(s.objects):
 if o.hide_render:continue
 if o.name.startswith(('Actual rounded articulated collar shell','Separate neck structural ring','Upper fitted collar extension','Upper collar edge around actual neck')):
  hide(o);hidden.append(o.name)
# Rebuild the real collar only around the neck. Lower edge curves higher at shoulders; source red jacket continues to sides.
bt=tree(body);N=128;V=[];F=[];rows=[]
for j in range(28):
 t=j/27;row=[]
 for i in range(N):
  a=math.tau*i/N;front=max(0,-math.sin(a));back=max(0,math.sin(a));bottom=-.017-.014*front**1.6-.006*back
  z=bottom+(0.044-bottom)*t
  d=Vector((math.cos(a),math.sin(a),0));p,n,k,dist=bt.ray_cast(Vector((0,-.004,z)),d)
  if p is None:raise RuntimeError('actual neck ray missing')
  # slight physical fabric rib variation along circumference without changing anatomy.
  off=.0038+.0006*math.sin(math.tau*t*4.6)*math.sin(math.pi*t)**2
  row.append(p+d*off)
 rows.append(row);V+=row
 if j:
  for i in range(N):F.append([(j-1)*N+i,(j-1)*N+(i+1)%N,j*N+(i+1)%N,j*N+i])
shell=mesh('V47 independently fitted narrow high collar',V,F,leather,neck,.0024,.0008)
for j,ma,r in [(0,dark,.0011),(5,dark,.0009),(15,dark,.00085),(26,steel,.00115)]:
 tube('V47 genuine narrow curved collar binding '+str(j),[p+Vector((0,0,.0004)) for p in rows[j]],r,ma,neck,True)
# Color the upper jacket side torso red where the former broad black bib obscured it, preserve black central neck.
colors=0
for o in (body,s.objects.get('V38 dense anatomical sculpted flexible suit shell')):
 if o is None:continue
 a=o.data.color_attributes.get('CostumeColor')
 if a is None:continue
 for v in o.data.vertices:
  x,y,z=v.co;X=abs(x)
  if .050<X<.181 and -.10<z<.013:
   w=smooth((X-.050)/.040)*smooth((.013-z)/.040)*smooth((z+.100)/.039)
   if w<.01:continue
   c=Vector(a.data[v.index].color[:3]);q=Vector((.31,.010,.020));a.data[v.index].color=(*(c.lerp(q,.90*w)),1);colors+=1
# Two existing genuinely separate round collar assemblies, rotate slightly farther outward as source profile, not new boxes.
pods={}
for sg,tag in [(1,'R'),(-1,'L')]:
 old=Vector((sg*.056,-.028,-.018));new=Vector((sg*.061,-.032,-.019))
 oa=Vector((sg*.29,-.91,.24)).normalized();na=Vector((sg*.50,-.85,.15)).normalized()
 T=Matrix.Translation(new)@oa.rotation_difference(na).to_matrix().to_4x4()@Matrix.Diagonal((1.045,1.045,1.045,1))@Matrix.Translation(-old)
 group=[o for o in s.objects if not o.hide_render and o.name.startswith(tag+' V15 rounded layered ornamental collar pod | ')]
 assert len(group)>=10, len(group)
 for o in group:o.matrix_world=T@o.matrix_world
 pods[tag]=len(group)
# Remove old visible upper rectangular ribs. Existing underlying flat straps and selected metal clasps preserved.
for o in list(s.objects):
 if o.hide_render:continue
 if any(k in o.name for k in ('separately fitted shoulder harness rounded rib','silver rim on shoulder rib')):
  hide(o);hidden.append(o.name)
# Physically modeled curved corrugated shoulder harness band as actual surface mesh—wavy rings along
# a true fitted path, not a series of floating square blocks. Front/back ends match existing dark straps.
gar=s.objects.get('V38 dense anatomical sculpted flexible suit shell');gt=tree(gar) if gar else bt
def frontback(x,z,side,off):
 ps=[]
 for tr in (bt,gt):
  p,n,k,d=tr.ray_cast(Vector((x,side*.9,z)),Vector((0,-side,0)))
  if p:ps.append(p)
 if not ps:return None
 p=max(ps,key=lambda q:side*q.y);return p+Vector((0,side*off,0))
def curve_resample(G,L):
 G=[Vector(p) for p in G];pts=[]
 for j in range(len(G)-1):
  a,b,c,d=G[max(0,j-1)],G[j],G[j+1],G[min(len(G)-1,j+2)]
  for i in range(18):
   t=i/18;pts.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 pts.append(G[-1]);dist=[0.]
 for a,b in zip(pts,pts[1:]):dist.append(dist[-1]+(b-a).length)
 tt=np.linspace(0,dist[-1],L);arr=np.array([tuple(p) for p in pts])
 return [Vector((np.interp(t,dist,arr[:,0]),np.interp(t,dist,arr[:,1]),np.interp(t,dist,arr[:,2]))) for t in tt],dist[-1]
hstats={}
for sg,tag in [(1,'R'),(-1,'L')]:
 res=[]
 for side in (-1,1):
  g=[]
  for x,z in [(.064,-.013),(.082,-.037),(.097,-.063),(.107,-.091),(.108,-.118),(.104,-.145)]:
   p=frontback(sg*x,z,side,.0095)
   if p:g.append(p)
  if len(g)<5:raise RuntimeError('actual harness path missing')
  P,L=curve_resample(g,160);V=[];F=[];M=24
  for j,p in enumerate(P):
   t=j/(len(P)-1);d=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized();a=d.cross(Vector((0,side,0))).normalized();b=d.cross(a).normalized()
   # Actual curved physical ribs, 13 around length, mildly taper at ends.
   rr=.0092*(.76+.24*math.sin(math.pi*t)**.4)+.00135*(.5+.5*math.cos(math.tau*14*t))**2
   for i in range(M):
    ang=math.tau*i/M;V.append(p+a*(rr*math.cos(ang))+b*(rr*.73*math.sin(ang)))
   if j:
    for i in range(M):F.append([(j-1)*M+i,(j-1)*M+(i+1)%M,j*M+(i+1)%M,j*M+i])
  F+=[list(range(M-1,-1,-1)),list(range((len(P)-1)*M,len(P)*M))]
  mesh(tag+' V47 actual corrugated fitted upper harness band '+str(side),V,F,rubber,torso)
  res.append({'vertices':len(V),'rib_count':14,'path_length_mm':L*1000})
 hstats[tag]=res
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v47-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v47.blend'),compress=True)
(R/'neck-harness-study-v47.json').write_text(json.dumps({'new_collar_vertices':len(rows)*N,'previous_study_objects_hidden':len(hidden),'garment_color_points_adjusted':colors,'original_pod_parts_repositioned':pods,'actual_corrugated_harness_bands':hstats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V47 neck/shoulder real inspection');cam=bpy.data.objects.new('V47 neck/shoulder real inspection',d);s.collection.objects.link(cam);cam.location=(.55,-1.15,.10);cam.rotation_euler=(Vector((0,-.015,-.19))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.73;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1000;s.cycles.samples=40;s.render.filepath=str(R/'v47-upper.png');bpy.ops.render.render(write_still=True)
