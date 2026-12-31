import bpy,math,json,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v69.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];brow=s.objects['Independent brows'];col=bpy.data.collections['01 Face, eyes & forehead ornament'];random.seed(7171)
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
def at(x,z):
 p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return p,n
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Existing licensed brow cards are retained. Small pose correction in physical world, following actual facial surface.
bounds={}
for sg in [-1,1]:
 P=[brow.matrix_world@v.co for v in brow.data.vertices if sg*(brow.matrix_world@v.co).x>0];assert P
 bounds[sg]=[(min(sg*p.x for p in P),max(sg*p.x for p in P)),(min(p.z for p in P),max(p.z for p in P))]
inv=brow.matrix_world.inverted();n=0
for v in brow.data.vertices:
 p=brow.matrix_world@v.co;sg=1 if p.x>0 else -1;xx,zz=bounds[sg];mid=sum(zz)/2;u=max(0,min(1,(abs(p.x)-xx[0])/(xx[1]-xx[0])))
 # Brow source is straighter and more substantial at the inner upper edge; avoid disturbing eyelid.
 z=mid+(p.z-mid)*1.075-.00075-.0004*math.sin(math.pi*u)
 prev,normal=at(p.x,p.z);q,norm=at(p.x,z)
 if prev is not None and q is not None:
  q.y+=p.y-prev.y;v.co=inv@q;n+=1
brow.data.update()
# Add a subtle density of genuine fine hairs to the visible upper brow arch using original actual card bounds,
# only where there is a valid skin intersection. No private images projected, existing CC0 alpha preserved.
mats=[]
for i,c in enumerate([(.033,.015,.011),(.023,.009,.008),(.044,.020,.016)]):
 m=bpy.data.materials.new('V71 subtle individually modeled brow shaft '+str(i));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.54;mats.append(m)
counts={}
for sg,tag in [(-1,'L'),(1,'R')]:
 xx,zz=bounds[sg];span=xx[1]-xx[0];lo=xx[0]+.13*span;hi=xx[1]-.13*span
 mid=sum(zz)/2;cu=bpy.data.curves.new(tag+' V71 individual fine actual brow shafts','CURVE');cu.dimensions='3D';cu.bevel_depth=.000025;cu.bevel_resolution=1
 for m in mats:cu.materials.append(m)
 count=0
 for i in range(155):
  u=random.uniform(.04,.97);x=sg*(lo+(hi-lo)*u)
  z=mid-.00035+.0019*math.sin(math.pi*u)+random.uniform(-.0011,.0011)*(1-.55*u)
  length=random.uniform(.0013,.0026)*(1-.45*u)+.00025
  P=[]
  for j in range(7):
   t=j/6;px=x+sg*length*t*.66;pz=z+length*(.86-.75*u)*t-.00035*t*t
   p,norm=at(px,pz)
   if p is not None:P.append(p+norm*(.0008+.0003*math.sin(math.pi*t)))
  if len(P)!=7:continue
  sp=cu.splines.new('POLY');sp.points.add(6);sp.material_index=random.randrange(len(mats))
  for j,(v,p) in enumerate(zip(sp.points,P)):v.co=(*p,1);v.radius=.88-.68*(j/6)**2
  count+=1
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);counts[tag]=count
# Physically authored subtle larger-scale skin hue variation in addition to existing pores, not a face photo.
skin=body.data.materials[1];nt=skin.node_tree;b=nt.nodes.get('Principled BSDF')
if b.inputs['Base Color'].is_linked:
 src=b.inputs['Base Color'].links[0].from_socket
 tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=270;no.inputs['Detail'].default_value=2.1;nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.93;ramp.inputs['To Max'].default_value=1.055;nt.links.new(no.outputs['Fac'],ramp.inputs['Value'])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.55;nt.links.new(src,mix.inputs[1]);nt.links.new(ramp.outputs['Result'],mix.inputs[2]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v71-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v71.blend'),compress=True)
(R/'face-brow-study-v71.json').write_text(json.dumps({'existing_brow_card_surface_vertices_reposed':n,'new_real_fine_brow_strands':counts,'source_skin_cc0_preserved':True,'draft_not_accepted':True},indent=2))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 PORTRAIT'));s.render.resolution_x=850;s.render.resolution_y=1020;s.cycles.samples=28;s.render.filepath=str(R/'v71-portrait.png');bpy.ops.render.render(write_still=True)
