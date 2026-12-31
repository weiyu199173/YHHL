import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v36.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];archive=bpy.data.collections['Previous studies • omitted from render (recoverable)']
def hide(o):
 if archive not in o.users_collection:archive.objects.link(o)
 for c in tuple(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 o.hide_render=True;o.hide_viewport=True
def mat(n,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em;return m
silver=mat('V37 side shin brushed gray metal',(.38,.44,.50),.37,.83);edge=mat('V37 dark satin metal edge',(.12,.15,.19),.35,.79);dark=mat('V37 shoe deep matte leather',(.015,.019,.025),.52,.08);ruby=mat('V37 red leather tongue',(.27,.008,.017),.39,.14);black=mat('V37 dark laces',(.009,.011,.014),.64,0);glow=mat('V37 scarlet ornamental lens',(.72,.004,.013),.31,.12,2.6)
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return t
def mesh(n,V,F,m,c,thick=0,bev=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if thick:so=o.modifiers.new('Separate real surface wall','SOLIDIFY');so.thickness=thick;so.offset=0
 if bev:be=o.modifiers.new('Small sculpted edge radius','BEVEL');be.width=bev;be.segments=3
 return o
def tube(n,P,r,m,c,cyc=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyc
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);c.objects.link(o);cu.materials.append(m);return o
def disk(n,p,r,d,m,c,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=p);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine rim','BEVEL');be.width=min(.00075,d*.23);be.segments=3;return o
def torus(n,p,r,minor,m,c,axis=(0,-1,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=p,major_radius=r,minor_radius=minor);o=bpy.context.object;o.name=n
 for cl in list(o.users_collection):cl.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();return o
bt=tree(body);stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 foot=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];shin=bpy.data.collections['10B '+label+' knee & shin shell']
 hidden=0
 # Precisely remove overlapping legacy tongue/lace/ankle rings and unfitted dangling lines from current visible scene.
 for o in list(s.objects):
  if o.hide_render or not o.name.startswith(tag+' '):continue
  n=o.name.lower()
  terms=('v15 front boot lace ring','v15 braided cross lace','independent red ankle tongue anatomical surface','v36 curved dark-red leather lace tongue','v36 leather vamp edge seam','v36 genuine black fitted lace','v36 visible gunmetal shoe eyelet','v36 dark eyelet insert','shin silver thin edge','ankle ornament circular bezel','ankle red luminous insert','layered ankle side round graphite socket','ankle side outer dark metal ring','ankle side red inset lens','ankle side darker inner cap','front ankle black indicator housing','vivid ankle red accent','shin guard | ankle_side_ring','shin guard | ankle_side_insert','boot | ankle_side_base','boot | ankle_indicator_ring','boot | ankle_indicator_center','v36 round ankle dark ornamental bezel','v36 round red inset trim','v36 round red optical ornament','fitted visible silver lateral upper shield','secondary brushed narrow shin rail')
  if any(k in n for k in terms):hide(o);hidden+=1
 up=s.objects[tag+' V36 new rounded boot | upper'];up.data.materials.clear();up.data.materials.append(dark)
 # Matte metal toe rather than blown silver toy sheen, geometry unchanged.
 o=s.objects[tag+' V36 continuous fitted real silver toe cap'];m=o.data.materials[0];b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.39;b.inputs['Metallic'].default_value=.80;b.inputs['Base Color'].default_value=(.44,.49,.54,1)
 ut=tree(up);ank=s.objects[tag+' boot | ankle_shell'];at=tree(ank)
 def f(x,z,off=0,trees=(ut,at)):
  hits=[]
  for tr in trees:
   p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
   if p:hits.append(p)
  return min(hits,key=lambda p:p.y)+Vector((0,-off,0)) if hits else None
 # Dense actually fitted leather tongue; smooth depth only while never crossing the current footwear surface.
 cx=sg*.09;N=31;rows=[];base=[]
 for z in np.linspace(-1.345,-1.266,45):
  w=.022+.005*math.sin(math.pi*(z+1.345)/.079)
  row=[f(cx+float(x),float(z),.0031) for x in np.linspace(-w,w,N)]
  if any(p is None for p in row):continue
  rows.append(row);base.append([p.y for p in row])
 for _ in range(3):
  changes=[]
  for i in range(1,len(rows)-1):
   for j in range(N):
    q=rows[i][j];y=.55*q.y+.225*(rows[i-1][j].y+rows[i+1][j].y)
    changes.append((q,min(y,base[i][j]+.001)))
  for p,y in changes:p.y=y
 V=[q for row in rows for q in row];F=[[i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j] for i in range(len(rows)-1) for j in range(N-1)]
 tongue=mesh(tag+' V37 densely conformed curved red lacing tongue',V,F,ruby,foot,.0015,.00045);tt=tree(tongue)
 for i in (0,N-1):tube(tag+' V37 tongue dark binding seam '+str(i),[row[i] for row in rows],.00085,dark,foot)
 def on_tongue(x,z,off=0):
  p,n,k,d=tt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  return p+n*off if p is not None and n.y<-.05 else (p+Vector((0,-off,0)) if p is not None else None)
 nlace=0
 for j,z in enumerate(np.linspace(-1.334,-1.275,6)):
  w=.018 if j==0 else .021
  for k in (-1,1):
   p=on_tongue(cx+w*k,float(z),.0019)
   if p:
    disk(tag+' V37 actual fitted dark metal eyelet '+str(j)+' '+str(k),p,.0028,.0020,edge,foot)
    disk(tag+' V37 actual dark eyelet center '+str(j)+' '+str(k),p+Vector((0,-.001,0)),.00145,.0007,dark,foot)
  P=[]
  for i in range(41):
   t=i/40;p=on_tongue(cx-w+2*w*t,float(z)+(t-.5)*(.0036 if j%2 else -.0036),.0028)
   if p:P.append(p)
  if len(P)>10:tube(tag+' V37 actual black lace over red tongue '+str(j),P,.00145,black,foot);nlace+=1
 # Only one meaningful outer-side red ankle circle, with fitted black housing, red lens and subtle lower heel dot.
 p,n,k,d=at.ray_cast(Vector((cx+sg*.5,-.004,-1.285)),Vector((-sg,0,0)))
 if p:
  q=p+Vector((sg*.0045,0,0));axis=(sg,0,0);disk(tag+' V37 outer ankle single dark circular housing',q,.016,.006,edge,foot,axis)
  torus(tag+' V37 single bright red decorative ankle ring',q+Vector((sg*.003,0,0)),.0123,.0015,glow,foot,axis);disk(tag+' V37 round red ankle face',q+Vector((sg*.0045,0,0)),.0083,.002,ruby,foot,axis)
 p,n,k,d=ut.ray_cast(Vector((cx+sg*.5,.031,-1.374)),Vector((-sg,0,0)))
 if p:disk(tag+' V37 lower tiny heel red visual accent',p+Vector((sg*.002,0,0)),.004,.0023,glow,foot,(sg,0,0))
 # Original design carries a broad silver upper calf tapering down the front-side edge. Fit independent real plate to
 # the existing actual guard shell and flexible organic calf. The old small silver trapezoid had wrong proportions.
 trees=[bt]
 for o in shin.objects:
  if o.hide_render or o.type!='MESH':continue
  if any(k in o.name for k in ('shin guard | core','shin guard | panel','shin guard | outer_side','genuine tapering lateral charcoal shell')):trees.append(tree(o))
 def side_hit(y,z,off=0):
  ps=[]
  for t in trees:
   p,n,k,d=t.ray_cast(Vector((sg*.8,y,z)),Vector((-sg,0,0)))
   if p is not None and sg*p.x>.033 and sg*p.x<.22:ps.append(p)
  return max(ps,key=lambda p:sg*p.x)+Vector((sg*off,0,0)) if ps else None
 rows2=[];N2=41;bounds=[]
 for z,lo,hi,slant in [(-1.010,.13,.76,.020),(-1.028,.09,.82,.018),(-1.049,.08,.82,.014),(-1.070,.06,.80,.012),(-1.089,.07,.63,.010),(-1.108,.06,.47,.006),(-1.135,.07,.43,.004),(-1.165,.08,.40,.003),(-1.195,.09,.36,.002),(-1.224,.11,.33,0),(-1.247,.19,.34,0)]:
  ys=[float(y) for y in np.linspace(-.12,.13,161) if side_hit(float(y),z,0)]
  if len(ys)<10:continue
  a,b=min(ys),max(ys);row=[]
  for t in np.linspace(lo,hi,N2):
   y=a+(b-a)*t;zz=z+slant*(t-.5);p=side_hit(y,zz,.0038)
   if p is None:break
   row.append(p)
  if len(row)==N2:rows2.append(row);bounds.append((row[0],row[-1]))
 V=[p for row in rows2 for p in row];F=[[i*N2+j,i*N2+j+1,(i+1)*N2+j+1,(i+1)*N2+j] for i in range(len(rows2)-1) for j in range(N2-1)]
 assert len(F)>100,(tag,len(F))
 panel=mesh(tag+' V37 actual broad tapered silver side calf plate',V,F,silver,shin,.0027,.0007)
 boundary=rows2[0]+[b for a,b in bounds[1:-1]]+rows2[-1][::-1]+[a for a,b in bounds[1:-1][::-1]]
 tube(tag+' V37 fitted continuous side calf bevel boundary',boundary,.0010,edge,shin,True)
 tr=tree(panel);p,n,k,d=tr.ray_cast(Vector((sg*.8,-.016,-1.047)),Vector((-sg,0,0)))
 if p:
  p+=Vector((sg*.002,0,0));disk(tag+' V37 small calf decorative round liner',p,.0065,.0021,edge,shin,(sg,0,0));torus(tag+' V37 tiny calf red rim',p+Vector((sg*.002,0,0)),.0046,.00075,glow,shin,(sg,0,0))
 # small dark under-cut in visual calf panel, nested on true laterally exposed base.
 p=side_hit(.022,-1.108,.006)
 if p:disk(tag+' V37 small recessed-looking calf red ornament',p,.0040,.0024,glow,shin,(sg,0,0))
 stats[tag]={'superseded_objects_hidden':hidden,'tongue_actual_fitted_rows':len(rows),'black_laces_on_actual_tongue':nlace,'new_shin_plate_rows':len(rows2),'new_shin_plate_faces':len(F)}
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=40;s.cycles.use_denoising=False;s.render.filepath='//v37-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v37.blend'),compress=True)
(R/'shoe-shin-study-v37.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V37 boot and calf inspection');cam=bpy.data.objects.new('V37 boot and calf inspection',d);s.collection.objects.link(cam);cam.location=(.80,-.70,-1.10);cam.rotation_euler=(Vector((0,-.025,-1.226))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.49;s.camera=cam;s.render.resolution_x=850;s.render.resolution_y=950;s.cycles.samples=40;s.render.filepath=str(R/'v37-boot.png');bpy.ops.render.render(write_still=True)
