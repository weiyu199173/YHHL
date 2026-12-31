import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path.cwd();M=R/'modules';bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v28.blend'));s=bpy.context.scene;body=s.objects['Continuous organic body and flexible suit']
col=bpy.data.collections.new('V29 separate fitted red jacket zipper, waist ornament and surface grain');s.collection.children.link(col)
def mat(n,c,r=.35,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
black=mat('V29 actual black woven zipper tape',(.015,.018,.022),.67,.10);silver=mat('V29 fine zipper teeth silver alloy',(.50,.56,.62),.28,.88);steel=mat('V29 dark engraved gray metal clasp',(.17,.21,.25),.35,.75)
def mesh(n,V,F,m,solid=0,bevel=0):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 if solid:so=o.modifiers.new('Separate fabric thickness','SOLIDIFY');so.thickness=solid;so.offset=0
 if bevel:be=o.modifiers.new('Small edge bevel','BEVEL');be.width=bevel;be.segments=3
 return o
def tube(n,P,r,m,cyclic=False):
 P=[p for p in P if p is not None]
 if len(P)<2:return None
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.use_cyclic_u=cyclic
 for v,p in zip(sp.points,P):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);col.objects.link(o);cu.materials.append(m);return o
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def mount(path,name,Mx):
 before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(M/path));objs=[o for o in s.objects if o not in before];cl=bpy.data.collections.new(name);s.collection.children.link(cl);count=0
 for o in objs:
  if o.type!='MESH':continue
  mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Mx@mw;o.name=name+' | '+o.name
  for c in list(o.users_collection):c.objects.unlink(o)
  cl.objects.link(o);count+=1
 for o in objs:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 return count
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Subtle shaped garment creases in exposed jacket flanks, away from existing central hardware.
nfold=0
for v in body.data.vertices:
 x,y,z=v.co;X=abs(x)
 if .035<X<.136 and -.415<z<-.125 and y<-.022:
  w=smooth((X-.035)/.038)*smooth((.136-X)/.024)*smooth((-.022-y)/.055)
  region=(math.exp(-((z+.21)/.062)**2)+.82*math.exp(-((z+.345)/.056)**2))*w
  wave=math.sin((z+.31)*166+X*62+(1 if x<0 else -.6))+.42*math.sin((z+.25)*258-X*77)
  d=.0016*region*wave
  if abs(d)>.000075:v.co.y+=d;nfold+=1
bt=tree(body);belt=tree(s.objects['Complete fitted waist belt'])
def hit(tr,x,z,off=0):
 p,n,k,d=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
 return None if p is None else p+Vector((0,-off,0))
def front(x,z,off=.002):return hit(bt,x,z,off)
# Keep earlier seam geometry in previous versions, hide obsolete narrow zipper tooth set here; actual replacement independent.
for o in s.objects:
 if o.name.startswith('Individual zipper tooth') or 'bright fine zipper parallel track' in o.name:o.hide_render=True;o.hide_viewport=True
# Dark woven strip carries genuine visible alternating metallic meshes, fitted to the actual curved jacket chest.
V=[];F=[];N=11;bounds=[]
for z in np.linspace(-.065,-.252,75):
 row=[front(float(x),float(z),.0039) for x in np.linspace(-.011,.011,N)]
 if any(q is None for q in row):continue
 j=len(V);V+=row;bounds.append((row[0],row[-1]))
 if j:
  for k in range(N-1):F.append([j-N+k,j-N+k+1,j+k+1,j+k])
assert F
mesh('V29 dark zipper fabric tape independent front garment strip',V,F,black,.0018)
for i in (0,1):tube('V29 zipper fabric bound edge '+str(i),[q[i] for q in bounds],.00085,steel)
def addbox(V,F,p,sizes):
 dx,dy,dz=[v/2 for v in sizes];i=len(V);V.extend([p+Vector((x,y,z)) for x,y,z in [(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]]);F.extend([[i+k for k in f] for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
teeth=0
for sg,tag in [(1,'R'),(-1,'L')]:
 V=[];F=[]
 for i in range(50):
  z=-.066-i*.00365-(.001825 if sg<0 else 0)
  p=front(sg*.0037,z,.0070)
  if p is None:continue
  addbox(V,F,p,(.0064,.0021,.0018));teeth+=1
 mesh(tag+' real individually disconnected metallic zipper tooth mesh',V,F,silver,0,.00030)
# Small sculpted slider and pull-tab, separate prop.
for name,x,z,size,material in [('dark backing',0,-.106,(.014,.004,.017),steel),('bright slider',0,-.105,(.0085,.003,.010),silver),('dark hanging tab',0,-.120,(.0075,.003,.017),black)]:
 p=front(x,z,.010)
 if p is not None:
  V=[];F=[];addbox(V,F,p,size);mesh('V29 zipper ornamental '+name,V,F,material,0,.0006)
# New independent fitted side waist pouches. Asymmetric angles and size echo real source; no mechanical function.
mounts=[]
for sg,tag,scale,zz,angle in [(1,'R',1.15,-.465,-.24),(-1,'L',1.03,-.472,.16)]:
 for o in s.objects:
  if o.name.startswith(tag+' ') and any(k in o.name for k in ('hip dark upper case','hip panel silver rim','hip side red visual marker','tapered hip dark upper case')):o.hide_render=True;o.hide_viewport=True
 x=sg*.118;p=hit(belt,x,zz,.003)
 if p is None:p=front(x,zz,.020)
 assert p is not None
 axis=Vector((sg*.34,-.94,.06)).normalized()
 Mx=Matrix.Translation(p)@Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((scale,scale,scale,1))
 n=mount('waist-pouch-v29.glb',tag+' V29 curved independent decorative waist pouch',Mx);assert n==11;mounts.append(n)
# Physically modeled surface texture for the high-resolution master. Existing photo-derived assets remain only approved CC0.
# Generated brush/scratch normals on visible metal or lacquer material if it has no normal already; avoid duplication.
seen=set();grain=0
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 for slot in o.material_slots:
  m=slot.material
  if not m or not m.use_nodes or m in seen:continue
  seen.add(m);n=m.name.lower();b=m.node_tree.nodes.get('Principled BSDF')
  if b is None or b.inputs['Normal'].is_linked or b.inputs['Metallic'].is_linked or b.inputs['Metallic'].default_value<.42:continue
  if not any(k in n for k in ('silver','metal','steel','lacquer','enamel','titanium','alloy','aluminum','aluminium','scarlet')):continue
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');ve=nt.nodes.new('ShaderNodeVectorMath');ve.operation='MULTIPLY';ve.inputs[1].default_value=(750,2600,460);nt.links.new(tc.outputs['Object'],ve.inputs[0])
  no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=1.8;nt.links.new(ve.outputs[0],no.inputs['Vector'])
  bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.095;bu.inputs['Distance'].default_value=.000075;nt.links.new(no.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
  if not b.inputs['Roughness'].is_linked:
   value=b.inputs['Roughness'].default_value;mapping=nt.nodes.new('ShaderNodeMapRange');mapping.inputs['To Min'].default_value=max(.12,value-.025);mapping.inputs['To Max'].default_value=min(.75,value+.032);nt.links.new(no.outputs['Fac'],mapping.inputs['Value']);nt.links.new(mapping.outputs['Result'],b.inputs['Roughness'])
  grain+=1
# Brief subtle luminous caustic glint on the actual red cable material, no overlay or fake geometry.
for m in bpy.data.materials:
 if 'deep crimson decorative flexible cable' in m.name.lower():
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Strength'].default_value=.50
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images);bpy.data.orphans_purge(do_recursive=True)
cam=s.camera;cam.location=(0,-3.7,-.54);cam.rotation_euler=(Vector((0,0,-.54))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.02;cam.data.dof.use_dof=False
s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath=str(R/'v29-front.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v29.blend'),compress=True)
(R/'jacket-study-v29.json').write_text(json.dumps({'independent_pouch_Bob_meshes':mounts,'actual_zipper_teeth':teeth,'subtle_jacket_wrinkle_vertices':nfold,'new_procedural_metal_grain_materials':grain,'draft_not_accepted':True},indent=2))
bpy.ops.render.render(write_still=True)
