import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v15.blend'));s=bpy.context.scene
body=s.objects.get('Continuous organic body and flexible suit')
def worldtree(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh();v=[ev.matrix_world@p.co for p in me.vertices];f=[tuple(p.vertices) for p in me.polygons];t=BVHTree.FromPolygons(v,f,all_triangles=False);ev.to_mesh_clear();return t
dg=bpy.context.evaluated_depsgraph_get();tree=worldtree(body,dg)
# Side profile landmarks digitized by hand from original private side view, independent of image-space frontal fit.
# The source is an approximate illustrated view, not a 3D scan. Align using eye height and median horizontal offset.
S=[('upper forehead',650,305),('forehead',658,327),('brow',661,350),('nasal root',654,369),('nose bridge',659,383),('nose tip',668,400),('upper lip ridge',657,425),('mouth edge',654,430),('lower lip',656,435),('chin groove',651,450),('chin',649,465)]
data=[]
for name,x,y in S:
 z=.164+(365-y)*.00110;p,n,k,d=tree.ray_cast(Vector((0,-1,z)),Vector((0,1,0)))
 if p is not None:data.append((name,x,y,z,p.y))
offset=np.median([y+x*.00110 for name,x,sy,z,y in data])
C=np.array([r[3] for r in data]);# Fit bounded changes: don't move frontal projected x/z evidence.
D=np.clip(np.array([offset-r[1]*.00110-r[4] for r in data]),-.0045,.0045)
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
def delta(p):
 x,y,z=p
 if z<.032 or z>.263 or y>-.016 or abs(x)>.088:return 0.
 i=np.argsort(C);dz=float(np.interp(z,C[i],D[i],left=0,right=0))
 # Mouth and nasal adjustments are localized narrower than forehead/brow/chin.
 wid=.024 if .077<z<.142 else .055
 zone=math.exp(-(abs(x)/wid)**2);front=smooth((-y-.022)/.052)
 v=dz*.75*zone*front
 # very subtle cheekbone fullness: volume rather than changing silhouette by most of the face.
 cheek=-.0019*math.exp(-((abs(x)-.043)/.018)**2-((z-.146)/.021)**2)*front
 return v+cheek
vals=[]
for v in body.data.vertices:
 d=delta(v.co)
 if abs(d)>1e-7:v.co.y+=d;vals.append(d)
# Keep the brows, lashes, eyes, face marker and existing skull-fitting hair inset synced. 
for o in s.objects:
 if o.type=='MESH' and o.name in ('Independent brows','Independent lashes','Separate organic eyes'):
  for v in o.data.vertices:v.co.y+=delta(v.co)
 if o.type=='CURVE' and any(k in o.name.lower() for k in ('eyebrow','lash','forehead fine lead','cheek cyan accent','brow')):
  inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   if sp.type=='BEZIER':
    for v in sp.bezier_points:
     p=o.matrix_world@v.co;dy=delta(p);p.y+=dy;v.co=inv@p
   else:
    for v in sp.points:
     p=o.matrix_world@Vector(v.co[:3]);p.y+=delta(p);v.co=(*(inv@p),1)
 if o.type=='MESH' and any(k in o.name for k in ['Forehead marker','Forehead cyan core','Fine red forehead ring']):
  p=o.matrix_world.translation;o.location.y+=delta(p)
# Real geometry of a subtle wetline and finely curved eyelid edge, using fitted face and prior front coordinates
# (only own procedural color, not a private image). Current V15 is same head x/z as V13.
dg=bpy.context.evaluated_depsgraph_get();tree2=worldtree(body,dg)
after=[]
for name,x,y,z,old in data:
 p,n,k,d=tree2.ray_cast(Vector((0,-1,z)),Vector((0,1,0)))
 if p is not None:after.append({'landmark':name,'before_mm':(offset-x*.00110-old)*1000,'after_mm':(offset-x*.00110-p.y)*1000})
col=bpy.data.collections.new('V16 depth-calibrated face accents and original microstructure');s.collection.children.link(col)
def material(n,c,rough=.4,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
wet=material('V16 restrained natural eyelid wetline',(.27,.11,.105),.30,.0)
def front(x,z,off=.00035):
 p,n,k,d=tree2.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p+n*off if p is not None and p.y<-.03 else None
def tube(n,pts,r,ma):
 pts=[p for p in pts if p is not None]
 if len(pts)<5:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for q,p in zip(sp.points,pts):q.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(ma)
for sg,tag in [(-1,'L'),(1,'R')]:
 # A delicately curved, near-invisible line immediately below actual mesh lower eyelid. Do not obscure the iris.
 p=[]
 for t in np.linspace(0,1,30):
  x=sg*(.024+.019*t);z=.159-.0025*math.sin(math.pi*t)
  q=front(x,z,.00021)
  if q:p.append(q)
 tube(tag+' tiny lower eyelid wetline',p,.00014,wet)
# More natural depth and skin optical variation. Native CC0 skin UV texture stays as base; layer only generated noise/roughness.
skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes.get('Principled BSDF')
b.inputs['Subsurface Weight'].default_value=.09;b.inputs['Specular IOR Level'].default_value=.36
# second subtle skin tone at medium scale; reduces waxy uniformity without makeup-heavy procedural marks.
if b.inputs['Base Color'].is_linked:
 src=b.inputs['Base Color'].links[0].from_socket
 tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=90;no.inputs['Detail'].default_value=2;no.inputs['Roughness'].default_value=.58;nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
 mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs['To Min'].default_value=.89;mp.inputs['To Max'].default_value=1.04;nt.links.new(no.outputs['Fac'],mp.inputs['Value'])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.24;nt.links.new(src,mix.inputs[1]);nt.links.new(mp.outputs['Result'],mix.inputs[2]);nt.links.new(mix.outputs['Color'],b.inputs['Base Color'])
# Lip surface micro creases in vertical direction: subtle independent procedural normal, restricted to existing lip mask.
if b.inputs['Normal'].is_linked:
 orig=b.inputs['Normal'].links[0].from_socket
 vc=next((n for n in nt.nodes if n.type=='VERTEX_COLOR' and n.layer_name=='MakeupMasksV11'),None)
 if vc:
  se=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(vc.outputs['Color'],se.inputs['Color']);tc=nt.nodes.new('ShaderNodeTexCoord');mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1800,700,350);nt.links.new(tc.outputs['Object'],mul.inputs[0])
  noi=nt.nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=1;noi.inputs['Detail'].default_value=2;nt.links.new(mul.outputs['Vector'],noi.inputs['Vector'])
  strength=nt.nodes.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.14;nt.links.new(se.outputs['Green'],strength.inputs[0])
  bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.00010;nt.links.new(strength.outputs['Value'],bu.inputs['Strength']);nt.links.new(noi.outputs['Fac'],bu.inputs['Height']);nt.links.new(orig,bu.inputs['Normal']);nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
# The iris should remain natural dark brown under white highlights, not bright orange.
eye=s.objects.get('Separate organic eyes')
if eye:
 for m in eye.data.materials:
  if m and m.use_nodes:
   nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.18;bs.inputs['Coat Weight'].default_value=.21;bs.inputs['Coat Roughness'].default_value=.13
   for n in nt.nodes:
    if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':n.inputs[2].default_value=(.63,.72,.79,1)
bpy.data.orphans_purge(do_recursive=True);assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=40;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v16-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v16.blend'),compress=True)
(R/'side-face-study-v16.json').write_text(json.dumps({'hand_digitized_approximate_side_landmarks':len(data),'changed_face_vertices':len(vals),'mean_absolute_depth_change_mm':float(np.mean(np.abs(vals))*1000),'max_absolute_depth_change_mm':float(np.max(np.abs(vals))*1000),'mean_abs_approximate_profile_residual_before_mm':float(np.mean([abs(x['before_mm']) for x in after])),'mean_abs_approximate_profile_residual_after_mm':float(np.mean([abs(x['after_mm']) for x in after])),'limitations':'manual side view, perspective and AI-generated views inconsistent; not a real scan, not user acceptance'},indent=2))
cam=s.camera
for name,loc,target in [('portrait',(.065,-.96,.197),(0,-.025,.132)),('profile',(0.99,.012,.20),(0,-.025,.133)),('front',(0,-3.7,-.54),(0,0,-.54))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if name in ('portrait','profile'):
  cam.data.type='PERSP';cam.data.lens=70;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((0,-.078,.16))).length;s.render.resolution_x=950;s.render.resolution_y=1140;s.cycles.samples=36
 else:cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.resolution_x=1000;s.render.resolution_y=1450
 s.render.filepath=str(R/('v16-'+name+'.png'));bpy.ops.render.render(write_still=True)
