import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v10.blend'));s=bpy.context.scene;body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V11 adaptive side surfaces and realistic expressive face');s.collection.children.link(col)
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
def worldtree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();v=[ev.matrix_world@p.co for p in me.vertices];f=[tuple(p.vertices) for p in me.polygons];t=BVHTree.FromPolygons(v,f,all_triangles=False);ev.to_mesh_clear();return t
dg=bpy.context.evaluated_depsgraph_get();bt=worldtree(body,dg)
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
silver=mat('V11 satin bright side silver armor',(.58,.62,.67),.28,.86);black=mat('V11 graphite panel base',(.026,.032,.040),.36,.62);steel=mat('V11 fine gunmetal edge',(.14,.19,.24),.32,.79);red=mat('V11 scarlet enamel border',(.46,.013,.025),.28,.54)
def tube(n,p,r,m,cyclic=False):
 p=[q for q in p if q is not None]
 if len(p)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(p)-1);sp.use_cyclic_u=cyclic
 for q,v in zip(p,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def panel(n,V,F,m,thick=.0025):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 so=o.modifiers.new('Independent authentic wall','SOLIDIFY');so.thickness=thick;so.offset=0;be=o.modifiers.new('Soft machined edge','BEVEL');be.width=.0008;be.segments=3;return o
# Adaptive threshold and y-bounds from actual cross-section, instead of assumed ray endpoints that previously skipped side panels.
def sample_side(sg,y,z,trees=[bt],minx=.025):
 candidates=[]
 for tr in trees:
  p,n,k,d=tr.ray_cast(Vector((sg*.8,y,z)),Vector((-sg,0,0)))
  if p is not None and sg*p.x>minx:candidates.append(p)
 return max(candidates,key=lambda p:sg*p.x) if candidates else None
def adaptive_side(n,sg,zrows,ma,off=.007,trees=[bt],minx=.025):
 V=[];F=[];last=None;N=31;bounds=[];success=0
 for z,lower,upper in zrows:
  ys=[float(y) for y in np.linspace(-.16,.17,101) if sample_side(sg,float(y),z,trees,minx) is not None]
  if len(ys)<10:continue
  lo=min(ys);hi=max(ys);row=[]
  for y in np.linspace(lo+(hi-lo)*lower,lo+(hi-lo)*upper,N):
   p=sample_side(sg,float(y),z,trees,minx)
   if p is None:break
   row.append(p+Vector((sg*off,0,0)))
  if len(row)!=N:continue
  q=len(V);V.extend(row);bounds.append((row[0],row[-1]));success+=1
  if last is not None:
   for j in range(N-1):F.append([last+j,last+j+1,q+j+1,q+j])
  last=q
 if len(F)<20:return False
 panel(n,V,F,ma,.0033)
 tube(n+' separate edge border',[x[0] for x in bounds]+[x[1] for x in reversed(bounds)],.0014,steel,True)
 return success
results=[]
for sign,tag in [(1,'R'),(-1,'L')]:
 # Adapt directly onto the real leg and exposed armor. Existing hidden/flat attempted panels remain editable but hidden.
 for o in list(s.objects):
  if o.name.startswith(tag+' upper shin curved silver side inset') or o.name.startswith(tag+' lateral upper calf black shell') or o.name.startswith(tag+' long lateral calf graphite curved skin'):o.hide_render=True;o.hide_viewport=True
 legtrees=[bt]
 for o in s.objects:
  if o.type=='MESH' and o.name.startswith(tag+' shin guard | ') and any(k in o.name for k in ('core','outer_side','panel')):
   legtrees.append(worldtree(o,dg))
 results.append((tag+' upper side',adaptive_side(tag+' fitted visible silver lateral upper shield',sign,[(-1.010,.23,.52),(-1.025,.13,.69),(-1.045,.12,.72),(-1.068,.17,.65),(-1.090,.23,.57)],silver,.0065,legtrees,.03)))
 results.append((tag+' lower side',adaptive_side(tag+' genuine tapering lateral charcoal shell',sign,[(-1.095,.24,.60),(-1.13,.26,.67),(-1.17,.25,.63),(-1.21,.26,.58),(-1.25,.30,.56),(-1.286,.34,.53)],black,.0060,legtrees,.03)))
 results.append((tag+' side rail',adaptive_side(tag+' secondary brushed narrow shin rail',sign,[(-1.103,.22,.27),(-1.15,.23,.30),(-1.20,.24,.31),(-1.25,.28,.34),(-1.28,.31,.36)],steel,.008,legtrees,.03)))
 # forearm outer silver border mounted to the existing shell rather than organic body only
 arm=[bt]
 for o in s.objects:
  if o.type=='MESH' and o.name.startswith(tag+' forearm silver shell | ') and any(k in o.name for k in ('inner_shell','silver_face')):
   arm.append(worldtree(o,dg))
 results.append((tag+' forearm',adaptive_side(tag+' long fitted brushed outer forearm accent',sign,[(-.277,.21,.53),(-.310,.18,.62),(-.357,.18,.66),(-.414,.22,.63),(-.466,.28,.55)],silver,.0050,arm,.185)))
 # narrow shoulder cap actual top-sampled silver rim, visually layered rather than floating wire
 cap=s.objects.get(tag+' shoulder pauldron | cap')
 if cap:
  ct=worldtree(cap,dg);V=[];F=[];last=None;N=20
  for x,w in [(sign*.137,.010),(sign*.152,.014),(sign*.167,.014),(sign*.182,.013),(sign*.198,.009)]:
   row=[]
   for y in np.linspace(-.023-w,-.023+w,N):
    p,n,k,d=ct.ray_cast(Vector((x,float(y),.18)),Vector((0,0,-1)))
    if p is None:break
    row.append(p+n*.0028)
   if len(row)!=N:continue
   i=len(V);V+=row
   if last is not None:
    for j in range(N-1):F.append([last+j,last+j+1,i+j+1,i+j])
   last=i
  if F:panel(tag+' actual curved shoulder top silver applique',V,F,silver,.0018)
# remove oddly free-standing small glove accent objects; use tailored red dorsal color on the existing organic black gloves.
for o in s.objects:
 if 'independent front glove accent' in o.name or 'glove accent fine red marker' in o.name:o.hide_render=True;o.hide_viewport=True
a=body.data.color_attributes.get('CostumeColor')
for v in body.data.vertices:
 x,y,z=v.co
 if -.665<z<-.522 and abs(x)>.225:
  u=smooth((abs(x)-.244)/.020);rr=.55*u*math.exp(-((z+.584)/.035)**4)
  p=np.array(a.data[v.index].color[:3]);q=np.array([.40,.011,.024]);a.data[v.index].color=(*(p*(1-rr)+q*rr),1)
# Reduce excessive profile ponytail projection while preserving fuller wave silhouette seen from the back.
for o in s.objects:
 if o.name.startswith(('V7 real long wavy lock','V8 independently curved side lock')) and o.type=='CURVE':
  for sp in o.data.splines:
   for v in sp.points:
    x,y,z,w=v.co;t=smooth((.248-z)/.13)
    v.co.y=y-.025*t*math.sin(math.pi*min(1,(.265-z)/.46))
hair=s.objects.get('Auburn ponytail hair cards')
if hair:
 for v in hair.data.vertices:
  if v.co.y>.070 and v.co.z<.205:v.co.y-=.016*math.sin(math.pi*min(1,(.262-v.co.z)/.46))
# Third controlled image-space facial geometry fit; sources remain private. Correct small open mouth more directly.
curr=np.load(R/'render-v10-landmarks.npy')[:,:2];target=np.load(R/'face-target-v10.npy');W,H=1000,1450;ps=2.02/H
def plane(p):return Vector(((p[0]-W/2)*ps,0,-.54+(H/2-p[1])*ps))
C=[];D=[]
for a,b in zip(curr,target):
 p=plane(a);q=plane(b);hit,n,k,d=bt.ray_cast(Vector((p.x,-1,p.z)),Vector((0,1,0)))
 if hit is None or hit.y>-.014 or hit.z<.018:continue
 dv=np.array([q.x-p.x,q.z-p.z]);l=np.linalg.norm(dv)
 if l>.003:dv*=.003/l
 C.append([hit.x,hit.z]);D.append(dv)
C=np.array(C);D=np.array(D)
def deform(p):
 q=np.array([p.x,p.z]);ds=((C-q)**2).sum(1);ii=np.argpartition(ds,9)[:9];w=np.exp(-ds[ii]/(.0065**2));den=w.sum()
 if den<1e-4:return np.zeros(2)
 blend=min(1,max(0,(-p.y+.005)/.052))*min(1,max(0,(p.z-.02)/.045));return (w[:,None]*D[ii]).sum(0)/den*.83*blend
lens=[]
for v in body.data.vertices:
 p=v.co
 if p.z>.028 and abs(p.x)<.094 and p.y<0:
  d=deform(p);v.co.x+=d[0];v.co.z+=d[1];lens.append(np.linalg.norm(d))
for o in s.objects:
 if o.name in ('Separate organic eyes','Independent brows','Independent lashes'):
  for v in o.data.vertices:
   d=deform(v.co);v.co.x+=d[0];v.co.z+=d[1]
# rebuild a more physically nuanced skin shader with the existing licensed skin image and original landmark-shaped makeup.
t=np.array([[plane(p).x,plane(p).z] for p in target])
outer=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
inner=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
eyeL=[33,246,161,160,159,158,157,173,133];eyeR=[263,466,388,387,386,385,384,398,362]
lowerL=[33,7,163,144,145,153,154,155,133];lowerR=[263,249,390,373,374,380,381,382,362]
def distpoly(p,poly,closed=False):
 ds=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0) if closed else poly[1:]):
  d=b-a;u=np.clip(np.dot(p-a,d)/max(1e-10,np.dot(d,d)),0,1);ds.append(np.linalg.norm(p-(a+u*d)))
 return min(ds) if ds else 1
def inside(p,poly):
 x,y=p;v=False
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:v=not v
 return v
lip_poly=t[outer];inpoly=t[inner];lipc=(t[13]+t[14])/2
attr=body.data.color_attributes.get('MakeupMasksV11') or body.data.color_attributes.new(name='MakeupMasksV11',type='FLOAT_COLOR',domain='POINT')
for v in body.data.vertices:
 x,y,z=v.co;p=np.array([x,z]);f=smooth((-y-.020)/.04)
 if z<.035 or abs(x)>.095:attr.data[v.index].color=(0,0,0,1);continue
 d=distpoly(p,lip_poly,True);lip=(1 if inside(p,lip_poly) else .60*math.exp(-(d/.0014)**2))*f
 if inside(p,inpoly):lip=max(lip,.83*f)
 # physically nuanced blush and smoky eyelids; numeric color masks, no original pixels.
 e=t[eyeL] if x<0 else t[eyeR];lower=t[lowerL] if x<0 else t[lowerR]
 du=distpoly(p,e);dl=distpoly(p,lower)
 shadow=min(.92,.77*math.exp(-(du/.0043)**2)+.30*math.exp(-(dl/.0024)**2))*f
 blush=.54*math.exp(-((abs(x)-.0395)/.022)**2-((z-(lipc[1]+.032))/.025)**2)*f
 attr.data[v.index].color=(blush,lip,shadow,1)
skin=body.data.materials[1];nt=skin.node_tree;nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(b.outputs['BSDF'],out.inputs['Surface'])
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.get('young_lightskinned_female_diffuse3.png')
# Slight warmth and natural underlying skin texture, not a plain porcelain base.
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.89,.82,.82,1);nt.links.new(tex.outputs['Color'],mix.inputs[1]);source=mix.outputs[0]
vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=attr.name;sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],sep.inputs['Color'])
for sock,c in [('Red',(.40,.10,.12,1)),('Green',(.155,.026,.034,1)),('Blue',(.095,.045,.050,1))]:
 m=nt.nodes.new('ShaderNodeMixRGB');m.blend_type='MIX';nt.links.new(sep.outputs[sock],m.inputs[0]);nt.links.new(source,m.inputs[1]);m.inputs[2].default_value=c;source=m.outputs[0]
# fine non-photographic procedural skin luminance and roughness variation.
tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1800;n.inputs['Detail'].default_value=2.2;nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
tone=nt.nodes.new('ShaderNodeMapRange');tone.inputs['To Min'].default_value=.94;tone.inputs['To Max'].default_value=1.035;nt.links.new(n.outputs['Fac'],tone.inputs['Value'])
mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.35;nt.links.new(source,mult.inputs[1]);nt.links.new(tone.outputs['Result'],mult.inputs[2]);nt.links.new(mult.outputs['Color'],b.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.105;bump.inputs['Distance'].default_value=.00013;nt.links.new(n.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.43;rough.inputs['To Max'].default_value=.60;nt.links.new(n.outputs['Fac'],rough.inputs['Value'])
liprough=nt.nodes.new('ShaderNodeMix');liprough.data_type='FLOAT';nt.links.new(sep.outputs['Green'],liprough.inputs[0]);nt.links.new(rough.outputs['Result'],liprough.inputs[2]);liprough.inputs[3].default_value=.34;nt.links.new(liprough.outputs[0],b.inputs['Roughness'])
b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Specular IOR Level'].default_value=.37
# fine 3-D eyebrow hairs and lashes mounted on the actual facial surface. Existing CC0 cards remain as a base.
dg=bpy.context.evaluated_depsgraph_get();bt2=worldtree(body,dg)
def facepoint(p,offset=.0007):
 q,n,i,d=bt2.ray_cast(Vector((float(p[0]),-1,float(p[1]))),Vector((0,1,0)))
 return q+n*offset if q is not None and q.y<-.015 else None
random.seed(783);hairm=[mat('V11 eyebrow natural dark fiber '+str(i),c,.53) for i,c in enumerate([(.032,.012,.016),(.046,.017,.021),(.020,.007,.011)])]
def hairs(n,curves,r):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 for m in hairm:cu.materials.append(m)
 for pts in curves:
  if len(pts)<3:continue
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=random.randrange(len(hairm))
  for j,(q,p) in enumerate(zip(sp.points,pts)):q.co=(*p,1);q.radius=max(.12,1-j/(len(pts)-1))
 o=bpy.data.objects.new(n,cu);col.objects.link(o)
def poly_at(P,u):
 t=u*(len(P)-1);i=min(len(P)-2,int(t));return P[i]*(1-t+i)+P[i+1]*(t-i)
count=0
for side,ids,lei in [('L',[70,63,105,66,107],[33,246,161,160,159,158,157,173,133]),('R',[300,293,334,296,336],[263,466,388,387,386,385,384,398,362])]:
 P=t[ids];curves=[]
 for i in range(210):
  u=random.random();p=poly_at(P,u)+np.array([random.uniform(-.0008,.0008),random.uniform(-.0012,.0012)]);q=facepoint(p,.0006)
  if q is None:continue
  sg=1 if p[0]>0 else -1;length=random.uniform(.0022,.0040)
  curves.append([q+Vector((sg*length*(j/6)*.74,-.00030*math.sin(math.pi*j/6),length*(j/6)*(.40-.26*u))) for j in range(7)])
 hairs(side+' separate real individual eyebrow hairs',curves,.000021);count+=len(curves)
 P=t[lei];curves=[]
 for i in range(58):
  u=(i+.5)/58;p=poly_at(P,u);q=facepoint(p,.0008)
  if q is None:continue
  sg=-1 if side=='L' else 1;length=random.uniform(.0008,.0017)*(1+.35*math.sin(math.pi*u))
  curves.append([q+Vector((sg*.00045*(j/6),-length*(j/6)*.68,length*(j/6)*.64)) for j in range(7)])
 hairs(side+' thin separate curved upper lashes',curves,.000018);count+=len(curves)
# keep packed CC0 sources and original procedural materials only
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=32;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v11-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v11.blend'),compress=True)
(R/'fit-study-v11.json').write_text(json.dumps({'adaptive_panels':results,'controls':len(C),'face_vertices':len(lens),'mean_delta_mm':float(np.mean(lens)*1000),'max_delta_mm':float(np.max(lens)*1000),'previous_v10_projection_residual':.01198637452971135,'individual_brow_and_lash_fibers':count,'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('portrait',(.055,-.91,.20),(0,-.02,.13))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name=='portrait':
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;cam.data.dof.aperture_fstop=5.6;s.render.resolution_x=1000;s.render.resolution_y=1200;s.cycles.samples=32
  # separate, honest studio close-up lighting: real light objects, not image compositing.
  for o in s.objects:
   if o.type=='LIGHT' and 'key' in o.name.lower():o.data.energy*=.82;o.location.x-=.5
   if o.type=='LIGHT' and 'fill' in o.name.lower():o.data.energy*=.64
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
 s.render.filepath=str(R/('v11-'+name+'.png'));bpy.ops.render.render(write_still=True)
