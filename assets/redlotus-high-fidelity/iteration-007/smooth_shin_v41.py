import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v40.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mat(n,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
silver=mat('V41 continuous tapered satin gray armor',(.36,.41,.46),.35,.85);edge=mat('V41 fitted matte black metal liner',(.034,.043,.051),.40,.63);glow=mat('V41 small crimson cosmetic light',(.76,.004,.012),.30,.10,2.4)
def mesh(n,V,F,m,c,thick,bev):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Actual removable shaped wall','SOLIDIFY');so.thickness=thick;so.offset=0
 be=o.modifiers.new('Continuous precise bevel','BEVEL');be.width=bev;be.segments=4
 return o
def tube(n,P,r,m,c,cyc=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);c.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,c,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine rounded edge','BEVEL');be.width=min(.0007,d*.23);be.segments=3;return o
def torus(n,p,r,minor,m,c,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=p,major_radius=r,minor_radius=minor);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();return o
bt=tree(body);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 shin=bpy.data.collections['10B '+label+' knee & shin shell'];boot=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];hidden=0
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  if any(k in o.name for k in ('V37 actual broad tapered silver side calf plate','V37 fitted continuous side calf bevel boundary','V37 small calf decorative round liner','V37 tiny calf red rim','V37 small recessed-looking calf red ornament','genuine tapering lateral charcoal shell','calf tapered seam','thin rear calf red status strip','rear heel red light insert','heel rear tiny dark pin')):
   hide(o);hidden+=1
 trees=[bt]
 for o in shin.objects:
  if o.hide_render or o.type!='MESH':continue
  if any(k in o.name for k in ('shin guard | core','shin guard | panel','shin guard | outer_side')):trees.append(tree(o))
 def surface(y,z):
  P=[]
  for tr in trees:
   p,n,k,d=tr.ray_cast(Vector((sg*.8,y,z)),Vector((-sg,0,0)))
   if p is not None and .025<sg*p.x<.23:P.append(p)
  return max(P,key=lambda p:sg*p.x) if P else None
 # Source upper broad trapezoid tapering down anterior side. Parameterize one smooth envelope over real support
 # instead of letting unrelated mesh layers make a discontinuous ray-sampled folded plate like V37.
 keys=[(-1.247,-.030,-.015),(-1.227,-.037,-.012),(-1.205,-.042,-.009),(-1.177,-.046,-.003),(-1.145,-.048,.003),(-1.120,-.050,.013),(-1.088,-.052,.035),(-1.065,-.052,.042),(-1.039,-.049,.046),(-1.018,-.041,.040)]
 zs=np.linspace(keys[0][0],keys[-1][0],65);samples=[];bounds=[];N=37
 for z in zs:
  lo=float(np.interp(z,[k[0] for k in keys],[k[1] for k in keys]));hi=float(np.interp(z,[k[0] for k in keys],[k[2] for k in keys]));Y=np.linspace(lo,hi,N);bounds.append(list(map(float,Y)))
  p=[surface(float(y),float(z)) for y in Y];valid=[sg*q.x for q in p if q is not None]
  if not valid:raise RuntimeError('missing side support')
  samples.append(max(valid))
 # smoothly outward envelope, never below any actual sampled surface at each row. Broader than V37 but no fold.
 envelope=[]
 for j,num in enumerate(samples):
  local=max(samples[max(0,j-3):min(len(samples),j+4)]);envelope.append(local+.0045)
 for _ in range(4):
  Q=envelope.copy()
  for i in range(1,len(envelope)-1):Q[i]=max(samples[i]+.0045,.25*envelope[i-1]+.50*envelope[i]+.25*envelope[i+1])
  envelope=Q
 V=[];backing=[]
 for j,z in enumerate(zs):
  y0,y1=bounds[j][0],bounds[j][-1];ym=(y0+y1)/2
  for i,y in enumerate(bounds[j]):
   t=i/(N-1);x=sg*(envelope[j]+.0018*math.sin(math.pi*t)**.95);V.append(Vector((x,float(y),float(z))))
   backing.append(Vector((x-sg*.0027,ym+(y-ym)*1.035,float(z))))
 F=[[j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i] for j in range(len(zs)-1) for i in range(N-1)]
 liner=mesh(tag+' V41 continuous black side shin gasket',backing,F,edge,shin,.0032,.0007)
 panel=mesh(tag+' V41 smooth broad upper tapered silver calf plate',V,F,silver,shin,.0028,.0007)
 P=V[:N]+[V[j*N+N-1] for j in range(1,len(zs)-1)]+V[-N:][::-1]+[V[j*N] for j in range(len(zs)-2,0,-1)]
 tube(tag+' V41 continuous edge silver-on-dark boundary',P,.00065,edge,shin,True)
 # Actual muted small ring on silver plate, not floating on earlier side geometry.
 pt=tree(panel);p,n,k,d=pt.ray_cast(Vector((sg*.8,.012,-1.047)),Vector((-sg,0,0)))
 if p:
  p+=Vector((sg*.002,0,0));disk(tag+' V41 small calf decorative dark socket',p,.0058,.0018,edge,shin,(sg,0,0));torus(tag+' V41 small red ring',p+Vector((sg*.0012,0,0)),.0045,.00075,glow,shin,(sg,0,0))
 # Refit rear heel marker to the actual new rounded footwear, replacing floating old pieces.
 up=s.objects[tag+' V36 new rounded boot | upper'];ut=tree(up);cx=sg*.09;p,n,k,d=ut.ray_cast(Vector((cx,.6,-1.379)),Vector((0,-1,0)))
 if p:
  q=p+Vector((0,.002,0));disk(tag+' V41 heel low red ornamental bezel',q,.0052,.0025,edge,boot,(0,1,0));disk(tag+' V41 heel subtle red optical detail',q+Vector((0,.0016,0)),.0036,.0017,glow,boot,(0,1,0))
 stats[tag]={'superseded_duplicate_or_floating_objects_hidden':hidden,'continuous_mesh_faces':len(F),'support_sample_rows':len(zs),'min_outward_clearance_mm':round(1000*min(a-b for a,b in zip(envelope,samples)),3)}

# V40 actual portrait showed the new temple clasp under the swept fibers. Move the independent Bob components
# to a measured visible hair surface (not an arbitrary floating location) and refit its fine decorative lead.
haircol=bpy.data.collections['02 Hair • discrete sculpted locks and individual fibers'];headcol=bpy.data.collections['03 Round headphones and crown decorative cables']
members=[o for o in headcol.objects if o.type=='MESH' and o.name.startswith('V40 left silver temple clasp ornament')]
base=next(o for o in members if 'base_dark' in o.name);oldcenter=sum((base.matrix_world@Vector(v) for v in base.bound_box),Vector())/8
hairpoints=[]
for o in haircol.objects:
 if o.type!='CURVE' or o.hide_render or not any(k in o.name for k in ('V22','V17 separated swept forehead','V39 distinct fine forelock','V23 contoured swept root')):continue
 for sp in o.data.splines:
  for v in sp.points:
   q=o.matrix_world@Vector(v.co[:3])
   if -.082<q.x<.014 and .187<q.z<.244 and q.y<-.065:hairpoints.append(tuple(q))
A=np.array(hairpoints);assert len(A)>100
def hair_y(x,z,rad=.009):
 sel=A[(A[:,0]-x)**2+(A[:,2]-z)**2<rad**2]
 return float(np.percentile(sel[:,1],5)) if len(sel)>6 else None
x,z=-.059,.207;hy=hair_y(x,z,.012)
if hy is not None:
 target=Vector((x,hy-.0021,z));delta=target-oldcenter
 for o in members:o.location+=delta
 for o in list(s.objects):
  if o.type=='CURVE' and o.name.startswith('V40 thin decorative temple-to-forehead hair lead'):hide(o)
 lead=[]
 for x,z in [(-.058,.214),(-.051,.222),(-.040,.227),(-.023,.226),(-.010,.223),(.007,.220)]:
  y=hair_y(x,z,.007)
  p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:y=min(p.y,y) if y is not None else p.y
  if y is not None:lead.append(Vector((x,y-.002,z)))
 if len(lead)>2:tube('V41 actual surface fitted thin temple forehead decoration',lead,.00072,edge,headcol)
else:delta=Vector((0,0,0))

bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v41-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v41.blend'),compress=True)
(R/'shin-study-v41.json').write_text(json.dumps({'sides':stats,'temple_clasp_measured_surface_sample_count':len(A),'visible_temple_clasp_adjustment_mm':delta.length*1000,'reason':'Actual V39 footwear preview showed V37 side plate folded through discontinuous ray hit geometry; continuous envelope instead','draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V41 calf repair inspection');cam=bpy.data.objects.new('V41 calf repair inspection',d);s.collection.objects.link(cam);cam.location=(.80,-.70,-1.10);cam.rotation_euler=(Vector((0,-.025,-1.226))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.49;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=40;s.render.filepath=str(R/'v41-boot.png');bpy.ops.render.render(write_still=True)
