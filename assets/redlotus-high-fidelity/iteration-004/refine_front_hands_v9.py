import bpy,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v8.blend'));s=bpy.context.scene;body=s.objects.get('Continuous organic body and flexible suit')
col=bpy.data.collections.new('V9 fitted costume seams, hand proportion and spine fine detail');s.collection.children.link(col)
def smooth(x):t=max(0,min(1,x));return t*t*(3-2*t)
# Reference wrist-to-fingertip ratio: 138/(1796-251) * 1.7m = 0.152m.
# Prior visible hand was ~0.21m. Retain continuous original topology and shrink only below cuffs.
before=[];after=[]
def handwarp(p):
 p=p.copy()
 if -.80<p.z<-.50 and abs(p.x)>.211:
  sg=1 if p.x>=0 else -1;w=smooth((-.50-p.z)/.040);c=Vector((sg*.265,-.038,-.506))
  f=Vector((c.x+(p.x-c.x)*.75,c.y+(p.y-c.y)*.79,c.z+(p.z-c.z)*.73))
  # slight natural relaxed finger bend toward palm, grows near fingertips
  bend=smooth((-.59-p.z)/.14)
  f.y-=.010*bend
  return p.lerp(f,w)
 return p
seen=set();edited=0
for o in s.objects:
 if o.type=='MESH' and (o==body or o.name.startswith('Hidden anatomical source') or ('glove' in o.name.lower() and not 'forearm' in o.name.lower())):
  if o.data in seen:o.data=o.data.copy()
  seen.add(o.data);inv=o.matrix_world.inverted()
  for v in o.data.vertices:
   p=o.matrix_world@v.co;q=handwarp(p)
   if (p-q).length>1e-6:
    if o==body:before.append(p.z);after.append(q.z)
    v.co=inv@q;edited+=1
# update posterior mounted geometry and existing costume surfaces according to actual transformed organic mesh.
dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(body.evaluated_get(dg),dg)
def hit(x,z,back=False,offset=.005):
 p,n,k,d=tree.ray_cast(Vector((x,1 if back else -1,z)),Vector((0,-1 if back else 1,0)));return p+n*offset if p is not None else None
def mat(n,c,r=.35,metal=0,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return m
black=mat('V9 microtextured black flexible seam',(.025,.028,.034),.52,.10);steel=mat('V9 subtle silver piping',(.37,.42,.48),.32,.76);armor=mat('V9 dark graphite armored casing',(.023,.030,.039),.34,.61);bright=mat('V9 polished silver highlights',(.62,.68,.75),.26,.85);red=mat('V9 sculpted red hard armor enamel',(.44,.014,.025),.25,.57);light=mat('V9 red decorative status light',(.9,.004,.008),.25,.1,3)
def put(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(m);return o
def box(n,p,size,m,rot=0):
 if p is None:return
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,n,m);o.scale=size;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('Precision corner radius','BEVEL');be.width=min(size)*.22;be.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def disk(n,p,r,d,m,axis=(0,-1,0)):
 if p is None:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p);o=put(bpy.context.object,n,m);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();be=o.modifiers.new('Fine rim','BEVEL');be.width=min(d*.2,.001);be.segments=3;return o
def tube(n,pts,r,m):
 pts=[p for p in pts if p is not None]
 if len(pts)<2:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for q,v in zip(pts,sp.points):v.co=(*q,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def conform(n,guide,r,m,back=False,off=.005):
 P=np.array(guide,float);pts=[]
 for j in range(len(P)-1):
  for i in range(18):
   x,z=cat(P[max(0,j-1)],P[j],P[j+1],P[min(len(P)-1,j+2)],i/18)
   pts.append(hit(float(x),float(z),back,off))
 pts.append(hit(*P[-1],back,off));return tube(n,pts,r,m)
# Replace angular frontal seams with sculpted finer dark stitching and thin bright inner bead.
for o in list(s.objects):
 if any(k in o.name for k in ['real conformal raised seam','rear curved hip silver seam','long rear thigh dark contour','rear cross thigh detail']):
  o.hide_render=True;o.hide_viewport=True
for sign,tag in [(1,'R'),(-1,'L')]:
 # Delicate black stitching around red upper chest does not dominate the source garment.
 for i,g in enumerate([
  [(.025,-.066),(.056,-.085),(.074,-.13),(.069,-.181),(.048,-.207)],
  [(.057,-.206),(.074,-.239),(.078,-.278),(.087,-.309),(.099,-.363)],
  [(.035,-.478),(.071,-.498),(.107,-.532),(.139,-.574)],
  [(.065,-.695),(.059,-.74),(.063,-.80),(.076,-.881)]
 ]):
  g=[(sign*x,z) for x,z in g];conform(tag+' fine sculpted black front seam '+str(i),g,.0014,black,False,.004)
  if i in [1,2]:conform(tag+' subtle metallic edge front seam '+str(i),[(x+sign*.002,z) for x,z in g],.00065,steel,False,.0045)
 # smoother rear hip seam and knee boundary
 for i,g in enumerate([[ (.040,-.456),(.084,-.478),(.108,-.515),(.136,-.555),(.145,-.606)],
                        [(.139,-.58),(.138,-.668),(.122,-.766),(.110,-.850),(.098,-.899)],
                        [(.052,-.650),(.088,-.66),(.126,-.678),(.14,-.678)]]):
  conform(tag+' smooth rear panel boundary '+str(i),[(sign*x,z) for x,z in g],.00125,steel if i==0 else black,True,.0055)
 # richer belt details under straps, irregular source-defined segments.
 for j,(x,z) in enumerate([(.066,-.393),(.104,-.408),(.138,-.423)]):
  p=hit(sign*x,z,False,.020)
  if p:
   box(tag+' layered belt decorative small port '+str(j),p,(.022,.013,.020),armor,sign*.25)
   disk(tag+' belt upper red recess '+str(j),p+Vector((0,-.008,0)),.0034,.003,light)
 # stylized sleeves: a flexible red cuff shell on top of guard, small double silver stripes.
 for j,z in enumerate([-.245,-.264]):
  p=hit(sign*.211,z,False,.016)
  if p:
   box(tag+' silver elbow cuff outer rim '+str(j),p,(.041,.010,.014),bright,sign*.18)
 # Hand knuckles should not appear empty in front; create small fitted red armor accents on front wrist & first fingers.
 for j,(x,z) in enumerate([(.258,-.522),(.272,-.552),(.283,-.58),(.284,-.607)]):
  p=hit(sign*x,z,False,.006)
  if p is not None and abs(p.x)>.216:
   box(tag+' independent front glove accent '+str(j),p,(.014,.006,.017),red,sign*.09)
   if j<2:disk(tag+' glove accent fine red marker',p+Vector((0,-.005,0)),.0028,.0025,light)
 # rounded rear shoulder piping: subtle angular silver cap boundary fitted beneath existing cap
 conform(tag+' fine rear shoulder red boundary',[(sign*x,z) for x,z in [(.131,-.047),(.152,-.052),(.173,-.067),(.181,-.085)]],.0018,bright,True,.009)
# Restore individual decorative spine segments as actually visible raised relief along entire narrow spine.
# V8 remount solved initial buried housing but joined original segment strips still partially recessed.
for j,z in enumerate(np.linspace(-.225,-.409,18)):
 p=hit(0,float(z),True,.036)
 if p:
  w=.036 if j<5 else .031 if j>10 else .034
  box('Individually fitted black spine vertebra %02d'%j,p,(w,.012,.009),armor)
  box('Spine vertebra bright inset %02d'%j,p+Vector((0,.007,.001)),(w*.77,.004,.0034),steel)
  for sg in [-1,1]:disk('Tiny spine fastener',p+Vector((sg*w*.4,.008,-.001)),.0015,.002,dark if False else armor,(0,1,0))
# Add synthetic high frequency microstructure to hard shell roughness, purely procedural and original.
c=0
for m in bpy.data.materials:
 if not m.use_nodes or m.name in ('CC0 skin – native UV','Synthetic red and black flexible suit'):continue
 if any(k in m.name.lower() for k in ('lacquer','brushed','armor','titanium','graphite','silver','metal','enamel','shell')):
  b=m.node_tree.nodes.get('Principled BSDF')
  if not b or b.inputs['Normal'].is_linked:continue
  nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=1050;tex.inputs['Detail'].default_value=2;tex.inputs['Roughness'].default_value=.58
  tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],tex.inputs['Vector']);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.07;bu.inputs['Distance'].default_value=.000095;nt.links.new(tex.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs['Normal'],b.inputs['Normal']);c+=1
# Fine natural grain of the red flexible suit: distinguish softer flexible panels from red hard plates.
m=body.data.materials[0];b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Coat Roughness'].default_value=.33
# Actual source remains fully packed and clean, no reference imagery.
bpy.data.orphans_purge(do_recursive=True)
assert len(bpy.data.images)==5 and all(im.packed_file for im in bpy.data.images)
s.cycles.use_denoising=False;s.cycles.samples=32;s.render.resolution_x=1000;s.render.resolution_y=1450;s.render.filepath='//v9-front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v9.blend'),compress=True)
(R/'hand-study-v9.json').write_text(json.dumps({'edited_vertices_including_hidden_anatomy_and_glove_parts':edited,'visible_hand_min_z_before':float(min(before)),'visible_hand_min_z_after':float(min(after)),'procedural_material_micro_bump_count':c,'new_collection_objects':len(col.objects),'draft_not_accepted':True},indent=2))
cam=s.camera
for name,loc,target in [('front',(0,-3.7,-.54),(0,0,-.54)),('back',(0,3.7,-.54),(0,0,-.54)),('side',(3.7,0,-.54),(0,0,-.54)),('front-quarter',(2.0,-3.2,-.54),(0,0,-.54))]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False;s.render.filepath=str(R/('v9-'+name+'.png'));bpy.ops.render.render(write_still=True)
