import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v100.blend'));s=bpy.context.scene
def mat(n,c,r,m,e=0):
 q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return q
dark=mat('V101 satin graphite decorative glove insert',(.023,.029,.038),.40,.58)
red=mat('V101 tiny red cosmetic finger inlay',(.27,.008,.018),.31,.5)
def evalmesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();V=[ev.matrix_world@v.co for v in me.vertices];F=[tuple(p.vertices) for p in me.polygons];ev.to_mesh_clear();return V,BVHTree.FromPolygons(V,F)
def patch(n,P,F,m,col,th=.0008):
 me=bpy.data.meshes.new(n);me.from_pydata(P,[],F);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 so=o.modifiers.new('Independent thin visual inset','SOLIDIFY');so.thickness=th;so.offset=0
 be=o.modifiers.new('Rounded inset wall','BEVEL');be.width=.00025;be.segments=3
 return o
def fit(o,sg,fracU,fracV,rows,cols,offset):
 V,tr=evalmesh(o);A=np.array([tuple(p) for p in V]);center=Vector(A.mean(0));normal=Vector((sg*.86,-.52,0)).normalized();vertical=Vector((0,0,1));lat=vertical.cross(normal).normalized()
 coords=[((p-center).dot(lat),(p-center).dot(vertical)) for p in V]
 ulim=(float(np.percentile([p[0] for p in coords],12)),float(np.percentile([p[0] for p in coords],88)))
 vlim=(float(np.percentile([p[1] for p in coords],12)),float(np.percentile([p[1] for p in coords],88)))
 c0=sum(ulim)/2;c1=sum(vlim)/2;w=(ulim[1]-ulim[0])*fracU/2;h=(vlim[1]-vlim[0])*fracV/2
 grid={};P=[];F=[]
 for j in range(rows):
  t=2*j/(rows-1)-1;ww=w*(.62+.38*max(0,1-t*t)**.6)
  for i in range(cols):
   u=2*i/(cols-1)-1
   q=center+lat*(c0+ww*u)+vertical*(c1+h*t)
   hit,n,k,d=tr.ray_cast(q+normal*.12,-normal)
   if hit is not None:grid[j,i]=len(P);P.append(hit+normal*offset)
 for j in range(rows-1):
  for i in range(cols-1):
   K=((j,i),(j,i+1),(j+1,i+1),(j+1,i))
   if all(k in grid for k in K):F.append(tuple(grid[k] for k in K))
 return P,F
stats={}
for sg,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['09 '+label+' glove and individual finger panels'];o=s.objects[tag+' V32 exact-anatomy dorsal scarlet glove plate']
 P,F=fit(o,sg,.70,.70,27,19,.0012);assert len(F)>140,(tag,len(F));patch(tag+' V101 actually fitted graphite central glove inset',P,F,dark,col,.0010)
 digits=[]
 for j in range(1,6):
  o=s.objects.get(tag+' V32 independent finger '+str(j)+' phalanx 3 dorsal panel')
  if o is None:continue
  P2,F2=fit(o,sg,.38,.68,13,9,.0008)
  if len(F2)<30:continue
  patch(tag+' V101 separate dark scarlet distal digit decoration '+str(j),P2,F2,red,col,.00065);digits.append({'digit':j,'actual_vertices':len(P2),'faces':len(F2)})
 stats[tag]={'actual_main_graphite_inset_vertices':len(P),'faces':len(F),'individual_red_digit_inlays':digits}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v101-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v101.blend'),compress=True)
(R/'glove-inlays-study-v101.json').write_text(json.dumps({'sides':stats,'all_independent_glove_geometry_retained':True,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V101 actual glove form inspection');cam=bpy.data.objects.new(d.name,d);s.collection.objects.link(cam);cam.location=(-.73,-.73,-.613);cam.rotation_euler=(Vector((-.27,-.025,-.613))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.24;s.camera=cam;s.render.resolution_x=750;s.render.resolution_y=950;s.cycles.samples=32;s.render.filepath=str(R/'v101-hand.png');bpy.ops.render.render(write_still=True)
