import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v61.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit'];shell=s.objects['V38 dense anatomical sculpted flexible suit shell']
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,w):return math.exp(-((x-c)/w)**2)
counts={}
for o in [body,shell]:
 a=o.data.color_attributes['CostumeColor'];count=0
 for v in o.data.vertices:
  x,y,z=v.co;X=abs(x)
  if not -.445<z<-.015 or X>.178:continue
  # The source jacket has red visible beyond its front central chest panel, black harness/back remain separate.
  front=smooth((.026-y)/.072);flank=smooth((X-.055)/.035)*smooth((.160-X)/.022)
  chest=flank*front*g(z,-.155,.095)
  low=flank*front*g(z,-.370,.068)*.66
  shoulder=smooth((X-.061)/.025)*smooth((.164-X)/.026)*smooth((-.015-z)/.038)*g(z,-.056,.046)*.58
  w=min(.88,chest*.92+low+shoulder)
  if w<.025:continue
  c=Vector(a.data[v.index].color[:3])
  # Only dark organically sculpted cloth regions are altered, not independent black rigging or skin.
  if c.x>.255 or c.x<.10 and c.x<c.y*.90:continue
  target=Vector((.285+.025*g(z,-.14,.08),.010,.019))
  a.data[v.index].color=(*(c.lerp(target,w)),1);count+=1
 counts[o.name]=count
# Source dark burgundy leather is rich but less plastic. Introduce physically local roughness variation while retaining actual material color.
m=shell.data.materials[0];nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Specular IOR Level'].default_value=.31
# The source has a slightly textured coating, not heavy clearcoat.
b.inputs['Coat Weight'].default_value=.085;b.inputs['Coat Roughness'].default_value=.36
if b.inputs['Roughness'].is_linked:
 prev=b.inputs['Roughness'].links[0].from_socket
 rng=nt.nodes.new('ShaderNodeMath');rng.operation='ADD';rng.inputs[1].default_value=.045;nt.links.new(prev,rng.inputs[0])
 clamp=nt.nodes.new('ShaderNodeClamp');clamp.inputs['Min'].default_value=.33;clamp.inputs['Max'].default_value=.66;nt.links.new(rng.outputs[0],clamp.inputs['Value']);nt.links.new(clamp.outputs[0],b.inputs['Roughness'])
else:b.inputs['Roughness'].default_value=.48
# Add a narrow constructed dark seam around the now visible red side, physically following high-density garment.
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get();ev=shell.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
col=bpy.data.collections['05 Torso • jacket, harness, belly casing, spine']
ma=bpy.data.materials.new('V62 narrow authored red-black leather piping');ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.047,.009,.014,1);b.inputs['Roughness'].default_value=.56
seams={}
for sg,tag in [(1,'R'),(-1,'L')]:
 P=[]
 for t in [i/89 for i in range(90)]:
  z=-.083-.316*t;x=sg*(.102+.019*math.sin(math.pi*t)-.013*t)
  p,n,k,d=bt.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
  if p is not None:P.append(p+n*.0008)
 if len(P)<65:continue
 cu=bpy.data.curves.new(tag+' V62 subtle shaped jacket panel seam','CURVE');cu.dimensions='3D';cu.bevel_depth=.00065;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
 for v,p in zip(sp.points,P):v.co=(*p,1)
 ob=bpy.data.objects.new(cu.name,cu);col.objects.link(ob);cu.materials.append(ma);seams[tag]=len(P)
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v62-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v62.blend'),compress=True)
(R/'leather-panels-study-v62.json').write_text(json.dumps({'actual_garment_color_vertices':counts,'new_actual_surface_seam_points':seams,'independent_black_harness_preserved':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V62 actual torso material comparison');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(.99,-.58,-.26);cam.rotation_euler=(Vector((0,-.012,-.29))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.79;s.camera=cam;s.render.resolution_x=900;s.render.resolution_y=1050;s.cycles.samples=38;s.render.filepath=str(R/'v62-torso.png');bpy.ops.render.render(write_still=True)
