import bpy,json,math,random,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v51.blend'));s=bpy.context.scene;col=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];random.seed(5252)
# Existing true hair surface is used as the support for curved raised crown clumps. No face photographs or projection.
dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
for o in col.objects:
 if o.hide_render or o.type!='MESH' or not any(k in o.name for k in ('hair base cap','swept forehead lock','asymmetric wave')):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();i=len(V);V.extend(ev.matrix_world@v.co for v in me.vertices);F.extend(tuple(i+k for k in p.vertices) for p in me.polygons);ev.to_mesh_clear()
assert F;bt=BVHTree.FromPolygons(V,F)
def hit(x,z):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p
def material(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Anisotropic'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.38;return m
core=material('V52 soft sculpted wine brown crest root',(.024,.006,.010),.43)
mats=[material('V52 flowing individual auburn crest strand '+str(i),c,r) for i,(c,r) in enumerate([((.026,.006,.011),.37),((.045,.011,.019),.34),((.065,.017,.027),.36),((.034,.008,.014),.40),((.082,.025,.039),.37)])]
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def sample(g,n=14):
 g=list(map(Vector,g));return [cat(g[max(0,i-1)],g[i],g[i+1],g[min(len(g)-1,i+2)],j/n) for i in range(len(g)-1) for j in range(n)]+[g[-1]]
N=0;strands=0;support=0
for k in range(8):
 # Slightly offset adjacent strokes follow the swept side part, not vertical strips.
 a=(k-3.5)*.0048
 G=[(.046+a*.55,.264+a*.20),(.031+a*.80,.284+a*.50),(.004+a*.75,.292+a*.92),(-.024+a*.40,.279+a*.93),(-.045+a*.22,.254+a*.75),(-.058+a*.14,.225+a*.40)]
 P=sample(G);sections=[]
 for j,p in enumerate(P):
  v=P[min(j+1,len(P)-1)]-P[max(0,j-1)];v.normalize();n=Vector((-v.y,v.x));t=j/(len(P)-1);w=.0032*(.27+.73*math.sin(math.pi*t)**.65);q=hit(p.x,p.y)
  if q is None:continue
  line=[]
  for i in range(11):
   b=(i-5)/5;xx=p.x+n.x*w*b;zz=p.y+n.y*w*b;h=hit(xx,zz)
   if h is None:line=[];break
   lift=.0006+.0030*max(0,1-b*b)**.9*math.sin(math.pi*t)**.6
   line.append(Vector((xx,h.y-lift,zz)))
  if len(line)==11:sections.append((j,line));support+=11
 # Longest natural contiguous supported section, avoids joining across missing regions.
 segments=[]
 for j,line in sections:
  if not segments or j!=segments[-1][-1][0]+1:segments.append([])
  segments[-1].append((j,line))
 if not segments:continue
 S=max(segments,key=len)
 if len(S)<20:continue
 points=[q for _,row in S for q in row];faces=[]
 for j in range(len(S)-1):
  for i in range(10):a=j*11+i;faces.append((a,a+1,a+12,a+11))
 me=bpy.data.meshes.new('V52 contoured crest ridge %02d'%k);me.from_pydata(points,[],faces);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(core)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('real layered hair cross-section','SOLIDIFY');so.thickness=.00055;so.offset=-1
 cu=bpy.data.curves.new('V52 continuous crest strand family %02d'%k,'CURVE');cu.dimensions='3D';cu.bevel_depth=.000031;cu.bevel_resolution=0
 for m in mats:cu.materials.append(m)
 for i in range(170):
  b=random.uniform(0,9.999);bias=random.uniform(-.0001,.00035);ph=random.uniform(0,math.tau);sp=cu.splines.new('POLY');sp.points.add(len(S)-1);sp.material_index=random.choices(range(5),[4,3,1.8,3,.55])[0]
  for j,(v,(_,row)) in enumerate(zip(sp.points,S)):
   t=j/(len(S)-1);u=max(0,min(9.999,b+.15*math.sin(ph+t*math.tau)));ix=int(u);q=row[ix].lerp(row[ix+1],u-ix);q.y-=.00024+bias*math.sin(math.pi*t);v.co=(*q,1);v.radius=max(.07,.90*(1-.84*t**5))
  strands+=1
 co=bpy.data.objects.new(cu.name,cu);col.objects.link(co);N+=1
assert N>=3,(N,support)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v52-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v52.blend'),compress=True)
(R/'crown-study-v52.json').write_text(json.dumps({'actual_supported_crown_ridges':N,'individual_crown_strands':strands,'surface_raycast_samples':support,'draft_not_accepted':True},indent=2))
