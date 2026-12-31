import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path.cwd();bpy.ops.wm.open_mainfile(filepath=str(R/'recovered-master-v55.blend'));s=bpy.context.scene
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();bt=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return bt
def mat(n,c,r,m,e=0):
 x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return x
black=mat('V56R rear ankle cosmetic dark molded surround',(.025,.029,.036),.40,.43);ruby=mat('V56R decorative red back ankle glossy insert',(.64,.007,.014),.25,.16,1.6);bright=mat('V56R slim luminous red accent',(.96,.021,.025),.26,.12,3.1)
stats={}
for sign,tag,label in [(1,'R','Right'),(-1,'L','Left')]:
 col=bpy.data.collections['10C '+label+' boot and ankle decorative trim'];trees=[tree(o) for o in col.objects if o.type=='MESH' and not o.hide_render and ('upper' in o.name.lower() or 'cuff' in o.name.lower() or 'ankle' in o.name.lower()) and not any(k in o.name.lower() for k in ('red','ring','indicator','tiny','insert','socket','light','eyelet','accent','circle','bezel'))];assert trees;cx=sign*.09
 # Decorative rear bar aligned to existing rounded heel upper; separate dark frame and bright inner strip,
 # source artwork shows a visible horizontal red detail at ankle height, not an invented device.
 def probe(z,hw):
  P=[]
  for x in np.linspace(cx-hw,cx+hw,39):
   h=[t.ray_cast(Vector((float(x),.65,z)),Vector((0,-1,0)))[0] for t in trees];h=[p for p in h if p is not None]
   if h:P.append(max(h,key=lambda p:p.y))
  return P
 candidates=[(z,len(probe(z,.016))) for z in np.linspace(-1.300,-1.260,25)];valid=[(float(z),n) for z,n in candidates if n==39]
 if not valid:raise RuntimeError('no support for visible rear ankle trim')
 z0=min(valid,key=lambda q:abs(q[0]+1.280))[0]
 count=[]
 for name,wd,ht,off,m,wall in [('dark surround',.018,.007,.0016,black,.0030),('red curved independent insert',.014,.0048,.0040,ruby,.0016),('bright narrow decorative highlight',.0105,.00155,.0052,bright,.0008)]:
  V=[];F=[];J=11;N=39
  for i,z in enumerate(np.linspace(z0-ht,z0+ht,J)):
   f=(i-(J-1)/2)/((J-1)/2);hw=wd*(.93+.07*(1-f*f));row=probe(float(z),hw)
   if len(row)!=N:continue
   a=len(V);V.extend(p+Vector((0,off,0)) for p in row)
   if a:
    for k in range(N-1):F.append((a-N+k,a-N+k+1,a+k+1,a+k))
  assert F
  me=bpy.data.meshes.new(tag+' V56R '+name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o);me.materials.append(m)
  for p in me.polygons:p.use_smooth=True
  so=o.modifiers.new('independent visual laminate thickness','SOLIDIFY');so.thickness=wall;so.offset=0
  be=o.modifiers.new('rounded shaped visual trim','BEVEL');be.width=min(wall*.20,.0005);be.segments=3
  count.append(len(V))
 stats[tag]={'rear_bar_center_z':z0,'actual_supported_vertices':count}
assert len(bpy.data.images)==5 and all(i.packed_file for i in bpy.data.images)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V30 FRONT'));s.render.resolution_x=1100;s.render.resolution_y=1600;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.filepath='//v56r-front.png';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'recovered-master-v56r.blend'),compress=True)
(R/'rear-ankle-study-v56r.json').write_text(json.dumps({'sides':stats,'draft_not_accepted':True},indent=2))
d=bpy.data.cameras.new('V56R real rear ankle inspection');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(.28,1.2,-1.10);c.rotation_euler=(Vector((0,.035,-1.285))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=.43;s.camera=c;s.render.resolution_x=800;s.render.resolution_y=900;s.cycles.samples=32;s.render.filepath=str(R/'v56r-heel.png');bpy.ops.render.render(write_still=True)
